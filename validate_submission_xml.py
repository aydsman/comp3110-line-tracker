"""Cross-check dataset/<case-id>/expected.xml against the canonical JSON labels.

This is QA's independent check for #35. It never writes the submission dataset or
the canonical labels; it only reads both and reports differences.
"""
import argparse
import json
import re
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

from evaluate_dataset import expected_targets, sha256
from validate_dataset import require, source_lines

NUMBER = re.compile(r"-?\d+")


def parse_int(value, field):
    require(isinstance(value, str) and NUMBER.fullmatch(value), f"mapping {field} must be an integer")
    return int(value)


def parse_expected_xml(path):
    """Return (targets by old line, old file name, new file name)."""
    require(path.is_file(), "expected.xml is missing")
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as error:
        raise ValueError(f"expected.xml is not valid XML: {error}") from error
    require(root.tag == "lineMappings", f"root element must be lineMappings, not {root.tag!r}")
    require(set(root.attrib) == {"old", "new"}, "root requires exactly old and new attributes")
    for side in ("old", "new"):
        name = root.get(side)
        require(bool(name), f"root {side} attribute must not be empty")
        require("/" not in name and "\\" not in name and ":" not in name and name not in (".", ".."),
                f"root {side} attribute must be a plain file name")

    pairs = set()
    targets = {}
    for row in root.findall("mapping"):
        require(set(row.attrib) == {"old", "new"}, "each mapping requires exactly old and new attributes")
        old = parse_int(row.get("old"), "old")
        new = parse_int(row.get("new"), "new")
        require(old >= 1, "mapping old must be one-based")
        require(new == -1 or new >= 1, "mapping new must be one-based or -1")
        require((old, new) not in pairs, f"duplicate mapping old={old} new={new}")
        pairs.add((old, new))
        targets.setdefault(old, set()).add(new)
    for old, values in targets.items():
        require(-1 not in values or values == {-1}, f"old={old} combines new=-1 with a positive target")
    return targets, root.get("old"), root.get("new")


def check_case(directory, canonical, case):
    """Compare one submission directory with its canonical manifest case."""
    targets, old_name, new_name = parse_expected_xml(directory / "expected.xml")
    expected = json.loads((canonical / case["expected"]).read_text(encoding="utf-8"))
    wanted = expected_targets(expected)
    old_source = canonical / case["old"]
    new_source = canonical / case["new"]
    for side, name in (("old", old_name), ("new", new_name)):
        require(name == Path(case[side]).name, f"submitted {side} file {name!r} does not match {Path(case[side]).name!r}")
        submitted = directory / name
        require(submitted.is_file(), f"submitted {side} file {name!r} is missing")
        require(sha256(submitted) == sha256(canonical / case[side]), f"submitted {side} bytes differ from canonical source")
    old_lines = source_lines(old_source)
    new_lines = source_lines(new_source)
    for old, values in targets.items():
        require(old <= len(old_lines), f"old={old} is outside the {len(old_lines)}-line old file")
        for new in values - {-1}:
            require(new <= len(new_lines), f"old={old} new={new} is outside the {len(new_lines)}-line new file")

    require(set(targets) == set(wanted),
            f"labeled old lines differ: XML has {len(targets)}, canonical has {len(wanted)}")
    normalized = {old: (set() if values == {-1} else set(values)) for old, values in targets.items()}
    mismatches = sorted(old for old, values in wanted.items() if normalized[old] != values)
    require(not mismatches, f"target sets differ for old lines {mismatches[:10]}")

    mappings = sum(len(values) for values in normalized.values())
    return {"case_id": case["id"], "labeled_old_lines": len(wanted),
            "positive_mappings": mappings, "targets": normalized, "wanted": wanted}


def check_collection(dataset_root, manifest_path):
    cases = json.loads(manifest_path.read_text(encoding="utf-8"))
    require(isinstance(cases, list) and cases, "Manifest must be a nonempty array")
    ids = [case["id"] for case in cases]
    require(len(ids) == len(set(ids)), "Duplicate case IDs")
    canonical = manifest_path.parent.resolve()
    require(dataset_root.is_dir(), f"Dataset directory does not exist: {dataset_root}")

    checked = []
    problems = []
    for case in cases:
        directory = dataset_root / case["id"]
        try:
            require(directory.is_dir(), f"missing submission directory: {case['id']}")
            checked.append(check_case(directory, canonical, case))
        except (OSError, ValueError, KeyError, TypeError) as error:
            problems.append(f"{case['id']}: {error}")

    known = {case["id"] for case in cases}
    extra = sorted(path.name for path in dataset_root.iterdir()
                   if path.is_dir() and path.name not in known and (path / "expected.xml").is_file())
    if extra:
        problems.append(f"submission directories without a canonical case: {extra}")

    total_lines = sum(entry["labeled_old_lines"] for entry in checked)
    total_mappings = sum(entry["positive_mappings"] for entry in checked)
    return {"checked": checked, "problems": problems,
            "labeled_old_lines": total_lines, "positive_mappings": total_mappings}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset_root", type=Path, nargs="?", default=Path("dataset"))
    parser.add_argument("--manifest", type=Path, default=Path("datasets/new/manifest.json"))
    args = parser.parse_args(argv)
    try:
        result = check_collection(args.dataset_root, args.manifest)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"XML cross-check failed: {error}", file=sys.stderr)
        return 1
    for entry in result["checked"]:
        print(f"PASS {entry['case_id']}: {entry['labeled_old_lines']} labeled old lines, "
              f"{entry['positive_mappings']} positive mappings")
    for problem in result["problems"]:
        print(f"FAIL {problem}", file=sys.stderr)
    print(f"Checked {len(result['checked'])} submission cases: {result['labeled_old_lines']} labeled old lines, "
          f"{result['positive_mappings']} positive mappings. Canonical JSON target sets match."
          if not result["problems"] else f"{len(result['problems'])} problem(s) found.")
    return 0 if not result["problems"] else 1


if __name__ == "__main__":
    sys.exit(main())
