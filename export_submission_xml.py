"""Export canonical new-dataset labels for the course XML collection."""
import argparse
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from validate_dataset import require, validate_case

ROOT = Path(__file__).resolve().parent


def collection():
    manifest = ROOT / "datasets/new/manifest.json"
    cases = json.loads(manifest.read_text(encoding="utf-8"))
    files = {}
    index = []
    for case in sorted(cases, key=lambda entry: entry["id"]):
        case_id = case["id"]
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", case_id), "Invalid case ID")
        directory = Path(case_id)
        require(directory / "expected.xml" not in files, f"Duplicate case ID: {case_id}")
        validate_case(manifest, case)
        fields = {"old": "old.txt", "new": "new.txt", "license_file": "LICENSE"}
        if "new_license_file" in case:
            fields["new_license_file"] = "LICENSE.new"
        for field, name in fields.items():
            source = (manifest.parent / case[field]).resolve()
            require(source.is_relative_to(manifest.parent), "Source path escapes dataset")
            files[directory / name] = source.read_bytes()

        expected = json.loads((manifest.parent / case["expected"]).read_text(encoding="utf-8"))
        rows = [(group["old_lines"][0], new) for group in expected["matches"]
                for new in group["new_lines"]]
        rows.extend((old, -1) for old in expected["deleted"])
        root = ET.Element("lineMappings", old="old.txt", new="new.txt")
        for old, new in sorted(rows):
            ET.SubElement(root, "mapping", old=str(old), new=str(new))
        ET.indent(root)
        files[directory / "expected.xml"] = ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"
        index.append({
            **case,
            **{field: (directory / name).as_posix() for field, name in fields.items()},
            "expected": (directory / "expected.xml").as_posix(),
            "canonical_expected": f"datasets/new/{case['expected']}",
            "case_type": "byte-identical control" if case["old_sha256"] == case["new_sha256"]
                         else "changed-version pair",
            "human_verification": "pending",
            "added_new_lines": expected["added"],
            "expected_xml_sha256": hashlib.sha256(files[directory / "expected.xml"]).hexdigest(),
        })
    files[Path("manifest.json")] = (json.dumps(index, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=ROOT / "dataset")
    parser.add_argument("--check", action="store_true", help="Verify an existing export without writing")
    args = parser.parse_args()
    try:
        files = collection()
        if args.check:
            require(args.output.is_dir() and not args.output.is_symlink(), "Missing export directory")
            entries = list(args.output.rglob("*"))
            require(not any(path.is_symlink() for path in entries), "Export contains a symlink")
            actual = {path.relative_to(args.output) for path in entries if path.is_file()}
            require(actual == files.keys(), "Export has missing or extra files")
            for relative, expected in files.items():
                require((args.output / relative).read_bytes() == expected,
                        f"{relative}: differs from validated canonical data")
        else:
            args.output.mkdir(exist_ok=False)
            for relative, content in files.items():
                path = args.output / relative
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(content)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"XML export failed: {error}", file=sys.stderr)
        return 1
    print(f"{'Verified' if args.check else 'Exported'} {len(files)} files from canonical JSON labels.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
