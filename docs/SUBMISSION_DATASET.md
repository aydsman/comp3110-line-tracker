# XML dataset and execution guide

Build from the reviewed project branch with Java 17 and Python 3.12 or newer. From the repository root, run:

```sh
./mvnw clean verify
java -jar target/line-tracker.jar map dataset/requests-version/old.txt dataset/requests-version/new.txt --advanced --format json
python3 validate_dataset.py
python3 export_submission_xml.py --check
```

On Windows use `mvnw.cmd clean verify` and `python` in place of `python3`. See [Getting Started](GETTING_STARTED.md) for the desktop launch commands. The separate mapping table change in PR #40 adds `--format table` alongside the existing interfaces.

## Inspect or regenerate the XML

The checked-in `dataset/` contains the 25 real-source cases from `datasets/new/manifest.json`. Synthetic fixtures remain in `datasets/development/`. Each case includes the original file bytes, license notices and `expected.xml`. The manifest records source revisions, hashes, development or reserved partition, annotation review evidence and distinct human verification status. Byte-identical controls do not count toward the changed-version minimum.

```sh
python3 export_submission_xml.py target/dataset-regenerated
python3 export_submission_xml.py --check target/dataset-regenerated
```

The export command requires a new directory. XML rows are sorted by old and new line. Line numbers start at one, new=-1 means an unmatched old line, and a split repeats the old line with each positive target. New-only lines appear as `added_new_lines` in the manifest. The exporter validates canonical coverage and provenance before writing. Its check mode detects any difference from the expected export, including altered bytes, missing files, duplicate or contradictory mappings and missing or out-of-bounds rows.

The exporter reads the canonical JSON annotations without invoking a matcher. Human verification is pending. Confirm the final selection meets the course minimum of five genuine changed-version pairs and 50 group-verified mappings after the team records its checks.

## Reproduce evaluation

```sh
python3 scripts/verify_release.py --jar target/line-tracker.jar --java "$JAVA_HOME/bin/java" --code-revision "$(git rev-parse HEAD)" --output target/submission-evaluation
```

For the full matrix, add `--existing-zip /path/to/EvaluationDataset.zip` using the privately supplied instructor archive. Keep that archive outside the submission dataset and repository. Without the archive the runner returns exit 3 after checking the available data. See [Evaluation](EVALUATION.md) for how to interpret the results.
