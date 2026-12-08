# Task 5 QA — labeled-old-line accuracy

Tracking issue: [#35](https://github.com/aydsman/comp3110-line-tracker/issues/35). Coordination and metric contract: [#31](https://github.com/aydsman/comp3110-line-tracker/issues/31). This is evaluation evidence for the later report, not a report and not a course submission.

Status: **implementation complete, final evidence pending integration**. The numbers below are a fresh run against `development` `be967fb` before the display, desktop and XML changes in #32, #33 and #34 merge. Rerun every affected table against the integrated revision before the report.

## Primary metric

An old line is correct only when its complete predicted target set equals its ground-truth target set.

- An unmatched old line is compared as the empty set and displayed as `-1`.
- A split is correct only when every new target is predicted and no extra target is added.
- Total = labeled old lines; incorrect = total - correct, including missing and wrong predictions.
- Accuracy = 100 * correct / total.
- A case with no labeled old lines has no accuracy (null), not a perfect score.
- Only annotated old lines are scored for the sparse instructor benchmark.
- Positive mapping-pair counts and pair precision/recall/F1 are supplementary. They never replace the labeled-line denominator.

## Tested build

| Item | Value |
| --- | --- |
| Code revision | `be967fbde5962df005ef728d4e81eefadef732dd` (`development`) |
| Package | `line-tracker-windows-x86_64-be967fbde596` |
| JAR SHA-256 | `202b9d256b194b33fe1a15b9e350e37337a4933d5a3d4d951f826a4958a5926f` |
| Java | bundled Eclipse Temurin `17.0.21+9` |
| Private benchmark | `EvaluationDataset.zip`, SHA-256 `d29b174a6b381ebf0a86ecd44981224d0da8c57259e7279270132f1cb945e604` |
| New dataset | `datasets/new/manifest.json`, 25 real pairs (20 development, 5 reserved test) |
| Fixtures | `datasets/development/manifest.json`, 7 synthetic cases |

Settings were frozen before these runs and the reserved test partition was not used for tuning; it is reported separately from development.

One rerun of the development-advanced set hit a transient 30-second timeout on `requests-auth` under local load. The failure was kept visible with its 315 labeled lines unscored, the case passed on retry, and the committed report is the complete rerun. This is the intended failure behavior, not a silent drop.

## Commands

```text
python evaluate_dataset.py datasets/new/manifest.json \
  --jar <package>/app/line-tracker.jar \
  --java <package>/runtime/bin/java.exe \
  --code-revision be967fbde5962df005ef728d4e81eefadef732dd \
  --settings '{"max_lcs_cells":4000000}' \
  --split development --output docs/qa/task5/new-development-baseline.json
```

Add `--advanced` for the advanced matcher. Use `--split test` for the reserved partition and `datasets/development/manifest.json` for fixtures. The provided benchmark is scored with:

```text
python evaluate_existing.py <private>/EvaluationDataset.zip \
  --jar <package>/app/line-tracker.jar \
  --java <package>/runtime/bin/java.exe \
  --code-revision be967fbde5962df005ef728d4e81eefadef732dd \
  --max-lcs-cells 8000000 --advanced \
  --output docs/qa/task5/existing-advanced-8m.json
```

## New dataset — primary accuracy

| Set | Mode | Cases | Labeled old lines | Correct | Incorrect | Accuracy | Positive expected | Positive predicted | Pair F1 (supplementary) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | baseline | 20 | 4,957 | 4,736 | 221 | **95.54%** | 4,912 | 4,666 | 97.31% |
| Development | advanced | 20 | 4,957 | 4,900 | 57 | **98.85%** | 4,912 | 4,849 | 99.15% |
| Reserved test | baseline | 5 | 87 | 62 | 25 | **71.26%** | 82 | 57 | 82.01% |
| Reserved test | advanced | 5 | 87 | 79 | 8 | **90.80%** | 82 | 74 | 94.87% |
| Fixtures | baseline | 7 | 11 | 10 | 1 | **90.91%** | 10 | 8 | 88.89% |
| Fixtures | advanced | 7 | 11 | 11 | 0 | **100.00%** | 10 | 10 | 100.00% |

The two empty-input fixtures (`both-empty`, `empty-to-content`) have no labeled old lines, so their accuracy is null. They are included in the case count but not in the denominator.

## Provided benchmark — primary accuracy

| Profile | Mode | Cases | Labeled old lines | Correct | Incorrect | Accuracy | Positive expected | Positive predicted | Pair F1 (supplementary) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Explicit 8m | baseline | 28/28 | 298 | 95 | 203 | **31.88%** | 253 | 51 | 32.89% |
| Explicit 8m | advanced | 28/28 | 298 | 248 | 50 | **83.22%** | 253 | 240 | 87.63% |
| Default 4m | baseline | 26/28 | 273 | 81 | 192 | 29.67% (incomplete) | 234 | 43 | 30.32% |
| Default 4m | advanced | 26/28 | 273 | 226 | 47 | 82.78% (incomplete) | 234 | 218 | 87.17% |

The default 4m profile fails `DeltaProcessor-1-2` (12 labeled lines) and `GC-1-2` (13 labeled lines), so those runs are incomplete and 25 labeled old lines are unscored. The failures stay visible in the reports; they are not silently dropped. The 8m profile completes all 28 comparisons.

DoubleCache is marked `CHECKED=FALSE` in the supplied archive. Checked-only labeled-line accuracy is 33.22% baseline and 86.71% advanced at 8m, with checked-reference pair F1 34.25% and 89.81%.

## Representative cases

| Case | Baseline | Advanced | Observation |
| --- | ---: | ---: | --- |
| `is-stream-functions` | 3/28 | 15/28 | Large mostly unchanged file with many edited/moved lines; advanced recovers half, so this is the main development-set gap. |
| `requests-status_codes` | 47/123 | 119/123 | Repeated similar names produce many baseline misses; advanced resolves most of them. |
| `requests-cookies` | 487/549 | 525/549 | Remaining misses cluster in repeated cookie-name assignments. |
| `strip-bom` | 8/14 | 14/14 | Short Node.js file; advanced matches the complete target sets. |
| `path-exists` | 15/23 | 19/23 | Four old lines still have an incomplete target set. |
| `certifi-main` | 1/2 | 1/2 | The one remaining error is unchanged by advanced mode. |
| `split-wrap` (fixture) | 1/2 | 2/2 | Baseline misses the split's second target; advanced reproduces the full split group. |

Full per-case counts are in the JSON reports under `docs/qa/task5/`.

## Human verification

Verification is **pending**. The tracker in [QA_VERIFICATION.md](QA_VERIFICATION.md) defines a required core of 13 real pairs and 190 mappings (at least two cases per member), with larger files listed as optional extended coverage. Each member must personally inspect the assigned source files and mappings and record the date, revision, corrections and ambiguities. A passing test or an earlier review is not a substitute. Until those records exist, the dataset is not human-verified and the XML cross-check in #34 cannot be called complete.

## Submission XML cross-check

QA owns an independent check that never edits the submission or the canonical labels:

```text
python validate_submission_xml.py dataset --manifest datasets/new/manifest.json
```

It reads `dataset/<case-id>/expected.xml`, enforces the #31 schema (one-based values, `new=-1` only on its own row, no duplicate pairs, plain file names, in-range lines), compares source bytes by hash, and requires every labeled old line's complete target set to match the canonical JSON, including splits and deletions. Extra or missing case directories are reported. It is ready now; the `dataset/` tree does not exist until #34 merges. The cross-check stays pending until then.

## Display check

The integrated CLI and desktop must show every old line in ascending order with its new target(s) or `-1`.

Pre-merge spot check of #32's CLI table (PR #40, head `8bdf7d69cb40`) against the committed fixtures:

- `datasets/development/insert-delete`: baseline `--format table` prints `1 → 2`, `2 → -1`, `3 → 3`, matching `expected.json` (old 2 deleted; new 1 and 4 added).
- `datasets/development/split-wrap`: advanced `--format table` prints `1 → 1`, `1 → 2`, `2 → 3`, so the split repeats the old line and does not also appear deleted.

This is a branch-level check only. The final integrated CLI and desktop check stays pending until #32 and #33 merge, and is recorded here against the integrated revision.

## Remaining work in #35

- Rerun all tables against the integrated revision after #32, #33 and #34 merge.
- Cross-check `dataset/**/expected.xml` against the verified canonical labels with `validate_submission_xml.py`, including `-1` deletions and split targets.
- Verify the integrated CLI and desktop show every old line, including `-1`.
- Collect the four personal verification records and update the tracker.
