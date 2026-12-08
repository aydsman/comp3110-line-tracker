# Dataset evaluator

Requires Python 3.9+ and a runnable Java CLI supporting `map OLD NEW` with one `old-new` pair per stdout line. Run one manifest at a time to keep existing/new datasets separate. The evaluator uses the team's annotation validator and never edits expected answers.

From the repository root, after building the matcher JAR, run:

```powershell
python evaluate_dataset.py datasets/new/manifest.json --jar target/line-tracker.jar --code-revision 2f133fc2e52799da717a70449b4a099aedbe30fc --settings '{"max_lcs_cells":4000000}' --split development --output results/new-baseline.json
```

The revision above identifies the baseline used for the first run. Supply the actual build revision and effective settings for each future binary. Use `--java 'C:/Program Files/Java/jdk-21/bin/java.exe'` if Java is absent from PATH. The development base currently lacks the Java build until the baseline PR is integrated. The evaluator itself can be checked with `python -m unittest -v test_evaluate_dataset` and `python validate_dataset.py`.

The manifest is a nonempty JSON array. Each case needs a unique string `id` and relative `old`, `new`, and `expected` paths. Review and development/test fields are retained in the report. Gold JSON follows `docs/DATASET.md`, including complete line coverage. Paths must remain inside the manifest directory. Source line counting uses Java's CR/LF convention, including blank lines and empty files.

The primary metric is labeled-old-line accuracy. An old line is correct only when its complete predicted target set equals its ground-truth target set. An unmatched old line is compared as the empty set and displayed as `-1`; a split requires every target and no extra target. Total is the number of labeled old lines and incorrect = total - correct. Each successful case also reports supplementary pair precision, recall, F1, positive mapping-pair counts (expected and predicted), missing/unexpected pairs, inferred added/deleted lines, exact split-group accuracy, unmatched-line classification accuracy, and elapsed time. Positive pair counts and F1 never replace the labeled-line denominator.

When both pair sets are empty, precision/recall/F1 are 1. If only one is empty, all three are 0. A case with no labeled old lines has no primary accuracy (null), not a perfect score. The report counts empty expected-pair cases separately. Aggregate micro scores pool counts across successful files. They are not the average of file scores.

File errors, malformed mappings, nonzero CLI exits, and timeouts are recorded per case. Later cases still run. A failed case has no primary score, but its labeled-old-line and positive-pair counts are recorded separately so they cannot disappear from a success percentage; the report lists `failed_labeled_old_lines` and `failed_positive_expected_pairs`. Any failure makes the report incomplete and returns exit code 1. Exit code 0 means every selected case ran successfully, including cases where the matcher missed mappings. Argument syntax errors return 2.

Reports are replaced atomically and include source/annotation hashes, manifest and JAR hashes, reported code revision/settings, Java/Python versions, platform, and review status. The caller supplies the revision and settings, so these values do not independently prove the JAR's source. Keep the identified binary for reproduction. Times include JVM startup and one run per file, rather than isolated algorithm timing. Text CLI output has no group labels, so match-kind labels are not scored and unmatched lines are inferred from the absence of a positive pair. Pending annotations remain draft evidence.

Both evaluators recompute the primary accuracy from the recorded total and correct counts before writing a report. A report whose `incorrect_labeled_old_lines` or `labeled_line_accuracy` does not match its counts is rejected. `python validate_submission_xml.py dataset --manifest datasets/new/manifest.json` independently cross-checks the #34 submission XML against the canonical labels, including `-1` deletions and split targets.

The Task 3 branch depends on unmerged QA PRs #2 and #3. It contains 25 real pairs (20 development, five reserved test projects) and six separate fixtures. Add `--advanced` to invoke the CLI's advanced mode with frozen defaults. The command template and mode are recorded in the report. Output protection covers all manifest cases before any partition filter, including both revisions' license files.

The committed `docs/qa/task2-*.json` reports preserve the original 15-pair baseline run. The final metric implementation and fresh Task 5 runs live in [QA_TASK5.md](QA_TASK5.md) and `docs/qa/task5/`. See [the Task 3 handoff](QA_TASK3.md) for the earlier matrix, annotation reviews, supplied Eclipse archive, sparse-reference adapter, default memory-limit failures and separately declared 8m resource profile. The course ZIP remains local and is evaluated separately with `evaluate_existing.py`.

`evaluate_existing.py` scores only annotated old lines from XML `VERSION` 2 and later; version 1 is the common original. `NEW=-1` denotes a deletion. Reports include the full and checked-only labeled-line summaries because DoubleCache's `CHECKED=FALSE` references are retained.
