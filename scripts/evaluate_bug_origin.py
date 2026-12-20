#!/usr/bin/env python3
"""Evaluate the history tracer on one repository bug and controlled histories."""

import argparse
import json
from pathlib import Path
import sys
import tempfile

from trace_bug_origin import History, run, trace

ROOT = Path(__file__).resolve().parents[1]
FILE = "stock policy.py"
GOOD = "def can_order(stock):\n    return stock >= 1\n"
BAD = GOOD.replace(">= 1", ">= 0")
HELPERS = "\ndef name():\n    return 'store'\n\ndef limit():\n    return 10\n\ndef empty():\n    return None\n"
DUPLICATE = "\ndef can_reserve(stock):\n    return stock >= 0\n"
MISSING_GUARD = "def can_order(stock):\n    return stock != 0\n"


def fixture(repo, steps):
    run(["git", "init", "-q"], repo)
    path = repo / FILE
    commits = []
    for message, contents in steps:
        path.write_bytes(contents.encode("utf-8"))
        run(["git", "add", "--", FILE], repo)
        run(["git", "-c", "user.email=fixture@example.invalid", "-c",
             "user.name=Line Tracker fixture", "-c", "commit.gpgSign=false",
             "commit", "-qm", message], repo)
        commits.append(run(["git", "rev-parse", "HEAD"], repo).decode().strip())
    return commits


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jar", type=Path, default=ROOT / "target/line-tracker.jar")
    p.add_argument("--java", default="java")
    args = p.parse_args()
    cases = [
        ("semantic-edit", [GOOD, BAD, BAD + HELPERS, GOOD + HELPERS], 1, 0),
        ("whitespace-only-intermediate", [GOOD, BAD, BAD.replace("    ", "        "),
                                         GOOD.replace("    ", "        ")], 1, 0),
        ("function-moved", [GOOD + HELPERS, BAD + HELPERS, HELPERS + "\n" + BAD,
                            HELPERS + "\n" + GOOD], 1, 0),
        ("duplicate-line-ambiguity", [GOOD, BAD, BAD + DUPLICATE, GOOD + DUPLICATE], 1, 0),
        ("addition-only-guard", [MISSING_GUARD, MISSING_GUARD + HELPERS,
                                 MISSING_GUARD.replace("    return", "    if stock < 0:\n"
                                                       "        return False\n    return") + HELPERS],
         0, -1),
        ("comment-only-control", [GOOD, "# inventory policy\n" + GOOD], None, 0),
    ]
    results = []

    def score(name, history_repo, file, fix, expected, fixture_commits=None, kind="synthetic"):
        row = {"case": name, "kind": kind, "expected": expected, "modes": {}}
        for mode in ("advanced", "baseline"):
            report = trace(History(history_repo, file, args.jar, args.java, mode == "advanced"), fix)
            predicted = [item["revision"] for item in report["candidates"]]
            display = (lambda rev: fixture_commits.index(rev)) if fixture_commits else lambda rev: rev
            row["modes"][mode] = {"top_1": predicted[0] == expected if predicted else expected is None,
                                  "hit": expected in predicted if expected else not predicted,
                                  "candidates": list(map(display, predicted)),
                                  "reasons": [item["reason"] for item in report["traces"]],
                                  "mapped_hops": sum(len(item["hops"]) for item in report["traces"])}
        if fixture_commits and expected:
            row["expected"] = fixture_commits.index(expected)
        results.append(row)

    for name, versions, expected_at, probe_stock in cases:
        with tempfile.TemporaryDirectory(prefix="line-tracker-eval-") as temp:
            repo = Path(temp)
            commits = fixture(repo, [(f"fixture version {i}", v) for i, v in enumerate(versions)])
            expected = commits[expected_at] if expected_at is not None else None
            # The fixture oracle is behavior, independent of matcher output.
            for i, version in enumerate(versions):
                result = run([sys.executable, "-I", "-c", version +
                              f"\nprint(can_order({probe_stock}))\n"], repo).decode().strip()
                assert result == str(expected_at is not None and expected_at <= i < len(versions) - 1), (
                    name, i, result)
            score(name, repo, FILE, commits[-1], expected, commits)

    score("unicode-boundary-whitespace", ROOT,
          "src/main/java/edu/comp3110/linetracker/Normalizer.java",
          "a2c5f16679cc5d5fea508fbcb42e9bee52837dff",
          "933763e319f6ba8b9d90defc04ab7f49d5d92cfd", kind="repository")
    summary = {}
    for mode in ("advanced", "baseline"):
        positive = [row["modes"][mode] for row in results if row["expected"] is not None]
        negative = [row["modes"][mode] for row in results if row["expected"] is None]
        summary[mode] = {"positive_cases": len(positive),
                         "top_1_hits": sum(row["top_1"] for row in positive),
                         "candidate_set_hits": sum(row["hit"] for row in positive),
                         "negative_controls": len(negative),
                         "negative_controls_without_candidates": sum(row["hit"] for row in negative)}
    print(json.dumps({"summary": summary, "cases": results}, indent=2))
    advanced = {r["case"]: r["modes"]["advanced"] for r in results}
    for case in ("semantic-edit", "whitespace-only-intermediate", "unicode-boundary-whitespace"):
        assert advanced[case]["top_1"], case
    assert advanced["whitespace-only-intermediate"]["mapped_hops"] > 0
    assert advanced["comment-only-control"]["hit"]
    assert not advanced["addition-only-guard"]["hit"]


if __name__ == "__main__":
    main()
