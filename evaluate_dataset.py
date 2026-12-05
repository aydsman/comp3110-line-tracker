"""Evaluate the Java map CLI against one dataset manifest (Python 3.9+)."""

import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from validate_dataset import require, validate_case


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def metrics_from_counts(expected_count, predicted_count, correct):
    if expected_count == predicted_count == 0:
        precision = recall = f1 = 1.0
    elif expected_count == 0 or predicted_count == 0:
        precision = recall = f1 = 0.0
    else:
        precision = correct / predicted_count
        recall = correct / expected_count
        f1 = 2 * correct / (expected_count + predicted_count)
    return {"true_positives": correct, "expected_pairs": expected_count,
            "predicted_pairs": predicted_count, "precision": precision,
            "recall": recall, "f1": f1}


def pair_metrics(expected, predicted):
    return metrics_from_counts(len(expected), len(predicted), len(expected & predicted))


def expected_targets(expected):
    """Map each labeled old line to its complete target set; empty means unmatched (-1)."""
    targets = {}
    for group in expected["matches"]:
        for old in group["old_lines"]:
            targets.setdefault(old, set()).update(group["new_lines"])
    for old in expected["deleted"]:
        targets[old] = set()
    return targets


def labeled_summary(cases):
    """Pool the primary metric over the cases that carry labeled old lines."""
    total = sum(case.get("labeled_old_lines", 0) or 0 for case in cases)
    correct = sum(case.get("correct_labeled_old_lines", 0) or 0 for case in cases)
    return reconcile({"labeled_old_lines": total, "correct_labeled_old_lines": correct,
                      "incorrect_labeled_old_lines": total - correct,
                      "labeled_line_accuracy": correct / total if total else None})


def reconcile(summary):
    """Recompute the primary accuracy from recorded counts so displayed totals cannot drift."""
    total = summary.get("labeled_old_lines")
    correct = summary.get("correct_labeled_old_lines")
    if total is None or correct is None:
        return summary
    require(total >= 0 and correct >= 0 and correct <= total, "Labeled counts are out of range")
    require(summary.get("incorrect_labeled_old_lines", total - correct) == total - correct,
            "Incorrect labeled total must equal total minus correct")
    accuracy = correct / total if total else None
    require(summary.get("labeled_line_accuracy") == accuracy,
            "Labeled accuracy must match the recorded counts")
    return summary


def parse_pairs(output, old_count, new_count):
    pairs = set()
    new_owners = {}
    targets_by_old = {}
    for line in output.splitlines():
        match = re.fullmatch(r"([1-9]\d*)-([1-9]\d*)", line)
        require(match is not None, f"Invalid CLI mapping: {line!r}")
        old, new = map(int, match.groups())
        require(old <= old_count and new <= new_count, "Predicted line outside input file")
        require((old, new) not in pairs, "Duplicate predicted pair")
        require(new not in new_owners, "New line belongs to multiple old lines")
        new_owners[new] = old
        targets_by_old.setdefault(old, []).append(new)
        pairs.add((old, new))
    for values in targets_by_old.values():
        targets = sorted(values)
        require(targets == list(range(targets[0], targets[-1] + 1)), "Nonconsecutive split targets")
    return pairs


def score_case(expected, predicted, old_count, new_count):
    gold = {(old, new) for group in expected["matches"]
            for old in group["old_lines"] for new in group["new_lines"]}
    deleted = set(range(1, old_count + 1)) - {old for old, _ in predicted}
    added = set(range(1, new_count + 1)) - {new for _, new in predicted}
    unmatched_errors = len(deleted ^ set(expected["deleted"])) + len(added ^ set(expected["added"]))
    splits = [group for group in expected["matches"] if group["kind"] == "split"]
    targets_by_old = {}
    for old, new in predicted:
        targets_by_old.setdefault(old, set()).add(new)
    correct_splits = sum(
        targets_by_old.get(group["old_lines"][0], set()) == set(group["new_lines"])
        for group in splits
    )
    labelled_targets = expected_targets(expected)
    correct_lines = sum(targets_by_old.get(old, set()) == wanted
                        for old, wanted in labelled_targets.items())
    labelled_total = len(labelled_targets)
    return {
        **pair_metrics(gold, predicted),
        "missing_pairs": sorted(gold - predicted),
        "unexpected_pairs": sorted(predicted - gold),
        "predicted_pairs_detail": sorted(predicted),
        "predicted_deleted": sorted(deleted), "predicted_added": sorted(added),
        "labeled_old_lines": labelled_total,
        "correct_labeled_old_lines": correct_lines,
        "incorrect_labeled_old_lines": labelled_total - correct_lines,
        "labeled_line_accuracy": correct_lines / labelled_total if labelled_total else None,
        "positive_expected_pairs": len(gold),
        "positive_predicted_pairs": len(predicted),
        "expected_split_groups": len(splits), "correct_split_groups": correct_splits,
        "split_group_exact_accuracy": correct_splits / len(splits) if splits else None,
        "unmatched_classification_correct": old_count + new_count - unmatched_errors,
        "unmatched_classification_total": old_count + new_count,
        "unmatched_classification_accuracy": 1 - unmatched_errors / (old_count + new_count) if old_count + new_count else 1.0,
    }


def evaluate_case(manifest_path, case, command, timeout, advanced=False):
    old_count, new_count = validate_case(manifest_path, case, check_provenance=False)
    base = manifest_path.parent
    old_path, new_path = base / case["old"], base / case["new"]
    expected_path = base / case["expected"]
    expected = json.loads(expected_path.read_text(encoding="utf-8"))
    for side, path in (("old", old_path), ("new", new_path)):
        if f"{side}_sha256" in case:
            require(sha256(path) == case[f"{side}_sha256"], f"{side}: manifest checksum differs")
    start = time.perf_counter()
    completed = subprocess.run(command + ["map", str(old_path), str(new_path)] + (["--advanced"] if advanced else []),
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    elapsed = (time.perf_counter() - start) * 1000
    require(completed.returncode == 0, f"CLI exit {completed.returncode}: {completed.stderr[:4000]}")
    predicted = parse_pairs(completed.stdout, old_count, new_count)
    return {
        "status": "ok", "old_line_count": old_count, "new_line_count": new_count,
        "old_sha256": sha256(old_path), "new_sha256": sha256(new_path),
        "expected_sha256": sha256(expected_path),
        "elapsed_ms_including_jvm_startup": elapsed,
        "cli_stderr": completed.stderr[:4000],
        **score_case(expected, predicted, old_count, new_count),
    }


def aggregate(cases):
    successful = [case for case in cases if case["status"] == "ok"]
    failed = [case for case in cases if case["status"] != "ok"]
    expected_total = sum(case["expected_pairs"] for case in successful)
    predicted_total = sum(case["predicted_pairs"] for case in successful)
    correct = sum(case["true_positives"] for case in successful)
    scores = metrics_from_counts(expected_total, predicted_total, correct) if successful else None
    split_total = sum(case.get("expected_split_groups", 0) for case in successful)
    split_correct = sum(case.get("correct_split_groups", 0) for case in successful)
    line_total = sum(case.get("unmatched_classification_total", 0) for case in successful)
    line_correct = sum(case.get("unmatched_classification_correct", 0) for case in successful)
    labelled_total = sum(case.get("labeled_old_lines", 0) for case in successful)
    labelled_correct = sum(case.get("correct_labeled_old_lines", 0) for case in successful)
    failed_labeled = sum(case.get("labeled_old_lines", 0) or 0 for case in failed)
    failed_positive = sum(case.get("positive_expected_pairs", 0) or 0 for case in failed)
    return reconcile({"successful_cases": len(successful), "failed_cases": len(failed),
            "empty_expected_pair_cases": sum(case["expected_pairs"] == 0 for case in successful),
            "micro_over_successful_cases": scores,
            "labeled_old_lines": labelled_total,
            "correct_labeled_old_lines": labelled_correct,
            "incorrect_labeled_old_lines": labelled_total - labelled_correct,
            "labeled_line_accuracy": labelled_correct / labelled_total if labelled_total else None,
            "positive_expected_pairs": expected_total,
            "positive_predicted_pairs": predicted_total,
            "failed_labeled_old_lines": failed_labeled,
            "failed_positive_expected_pairs": failed_positive,
            "expected_split_groups": split_total, "correct_split_groups": split_correct,
            "split_group_exact_accuracy": split_correct / split_total if split_total else None,
            "unmatched_classification_accuracy": line_correct / line_total if line_total else (1.0 if successful else None),
            "total_elapsed_ms_including_jvm_startup": sum(case.get("elapsed_ms_including_jvm_startup", 0) for case in successful)})


def write_report(path, report):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         prefix=path.name + ".", delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(report, handle, indent=2, allow_nan=False)
            handle.write("\n")
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--jar", type=Path, required=True)
    parser.add_argument("--java", default="java")
    parser.add_argument("--code-revision", required=True, help="Revision used to build the supplied JAR")
    parser.add_argument("--settings", required=True, help="JSON object describing effective matcher settings")
    parser.add_argument("--split", choices=("development", "test"))
    parser.add_argument("--advanced", action="store_true", help="Run the CLI's advanced matcher with frozen default settings")
    parser.add_argument("--timeout", type=float, default=30)
    parser.add_argument("--output", type=Path, default=Path("results/evaluation.json"))
    args = parser.parse_args(argv)
    try:
        require(args.timeout > 0 and args.timeout < float("inf"), "Timeout must be finite and positive")
        manifest_path = args.manifest.resolve()
        settings = json.loads(args.settings)
        require(isinstance(settings, dict), "Settings must be a JSON object")
        cases = json.loads(manifest_path.read_text(encoding="utf-8"))
        require(isinstance(cases, list) and cases, "Manifest must be a nonempty array")
        require(all(isinstance(case, dict) for case in cases), "Each manifest case must be an object")
        ids = [case["id"] for case in cases]
        require(all(isinstance(case_id, str) and case_id for case_id in ids), "Each case needs a nonempty string ID")
        require(len(ids) == len(set(ids)), "Duplicate case IDs")
        jar = args.jar.resolve()
        require(jar.is_file(), "JAR file does not exist")
        protected = {manifest_path, jar}
        for case in cases:
            for field in ("old", "new", "expected", "license_file", "new_license_file"):
                if field in case:
                    protected.add((manifest_path.parent / case[field]).resolve())
        require(args.output.resolve() not in protected, "Output must not overwrite dataset inputs or the JAR")
        if args.split:
            cases = [case for case in cases if case.get("split") == args.split]
        require(bool(cases), "No cases match the requested split")
        version = subprocess.run([args.java, "-version"], capture_output=True, text=True, timeout=args.timeout, check=True)
        results = []
        for case in cases:
            entry = {"case_id": case["id"], "split": case.get("split"),
                     "reviewer": case.get("reviewer"), "review_status": case.get("review_status", "unspecified")}
            try:
                entry.update(evaluate_case(manifest_path, case, [args.java, "-jar", str(jar)], args.timeout, args.advanced))
            except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
                entry.update(status="error", error=str(error))
                try:
                    expected = json.loads((manifest_path.parent / case["expected"]).read_text(encoding="utf-8"))
                    targets = expected_targets(expected)
                    entry["labeled_old_lines"] = len(targets)
                    entry["positive_expected_pairs"] = sum(len(values) for values in targets.values())
                except (OSError, ValueError, KeyError, TypeError):
                    pass
            results.append(entry)
            if entry["status"] == "ok":
                total = entry["labeled_old_lines"]
                if total:
                    print(f"{case['id']}: {entry['correct_labeled_old_lines']}/{total} labeled old lines correct "
                          f"({entry['labeled_line_accuracy']:.1%}); F1 {entry['f1']:.3f} (supplementary)")
                else:
                    print(f"{case['id']}: no labeled old lines; F1 {entry['f1']:.3f} (supplementary)")
            else:
                print(f"{case['id']}: {entry['error']}")
        report = {
            "schema_version": 1, "created_utc": datetime.now(timezone.utc).isoformat(),
            "complete": all(case["status"] == "ok" for case in results),
            "manifest": str(args.manifest),
            "manifest_sha256": sha256(manifest_path), "jar_sha256": sha256(jar),
            "evaluator_sha256": sha256(Path(__file__)),
            "validator_sha256": sha256(Path(__file__).with_name("validate_dataset.py")),
            "reported_code_revision": args.code_revision, "reported_matcher_settings": settings,
            "java_version": (version.stderr + version.stdout).strip(),
            "python_version": platform.python_version(), "platform": platform.platform(),
            "command_template": [args.java, "-jar", str(jar), "map", "OLD", "NEW"] + (["--advanced"] if args.advanced else []),
            "matcher_mode": "advanced" if args.advanced else "baseline",
            "selected_split": args.split,
            "primary_metric": "labeled_old_line_accuracy",
            "metric_definition": "An old line is correct only when its complete predicted target set equals its ground-truth target set. An unmatched old line is compared as the empty set and displayed as -1; splits require every target. Total = labeled old lines, incorrect = total - correct. Positive mapping-pair counts and pair precision/recall/F1 are supplementary.",
            "limitations": ["Review status is recorded without granting approval.",
                            "Runtime includes JVM startup; one run per case.",
                            "Revision and settings are supplied by the caller; JAR checksum identifies the executed binary.",
                            "The primary metric scores each labeled old line once; match-kind labels are not scored and unmatched lines are inferred from the absence of a positive pair.",
                            "Failed cases are excluded from pooled scores, their labeled counts are reported separately, and the run is incomplete."],
            **aggregate(results), "cases": results,
        }
        if report["labeled_old_lines"]:
            print(f"Primary labeled-old-line accuracy: total {report['labeled_old_lines']}, "
                  f"correct {report['correct_labeled_old_lines']}, "
                  f"incorrect {report['incorrect_labeled_old_lines']}, "
                  f"accuracy {report['labeled_line_accuracy']:.2%}")
        else:
            print("Primary labeled-old-line accuracy: total 0 (no labeled old lines)")
        print(f"Positive mapping pairs (supplementary): expected {report['positive_expected_pairs']}, "
              f"predicted {report['positive_predicted_pairs']}")
        if report["failed_cases"]:
            print(f"Unscored labeled old lines in failed cases: {report['failed_labeled_old_lines']}")
        write_report(args.output, report)
        print(f"Saved {args.output}")
        return 0 if report["complete"] else 1
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        print(f"Evaluation failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
