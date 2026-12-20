# Task 5 QA — labeled-old-line accuracy

Tracking issue: [#35](https://github.com/aydsman/comp3110-line-tracker/issues/35). Coordination and metric contract: [#31](https://github.com/aydsman/comp3110-line-tracker/issues/31). This is evaluation evidence for the later report, not a report and not a course submission.

Status: **implementation complete; final evidence rerun on integrated `development` `fb3b6a7` after #32, #34 and #46 merged; PR #47 merged at `d4e7c174`**. The desktop `-1` label is merged and the real-window smoke check passes on that revision. Ayden and Ali confirmed personal review of their four cases each on 2026-12-20; Aadi's personal verification record is still pending, so #35 remains open.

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
| Code revision | `fb3b6a78374efa7ef5df4b016cd45137db8db4ca` (`development`, after #32, #34 and #46) |
| Runner | `target/line-tracker.jar`, built from that revision |
| JAR SHA-256 | `9a2b4e18955c7c10e13f971596865dfd7cdfd3dad2bdb74b72124752a615f5d7` |
| Java | built with JDK `21.0.8` targeting Java 17; evaluated with the bundled Temurin `17.0.21+9` runtime |
| Private benchmark | `EvaluationDataset.zip`, SHA-256 `d29b174a6b381ebf0a86ecd44981224d0da8c57259e7279270132f1cb945e604` |
| New dataset | `datasets/new/manifest.json` plus the merged `dataset/` XML export, 25 real pairs (20 development, 5 reserved test) |
| Fixtures | `datasets/development/manifest.json`, 7 synthetic cases |

Settings were frozen before these runs and the reserved test partition was not used for tuning; it is reported separately from development.

All ten final runs on `fb3b6a7` completed without timeouts. The only failures are the two default 4m resource-guard cases described below; they stay visible as incomplete rather than being dropped.

PR #47 merged into `development` at `d4e7c1745e46a5852e99146694e2ef3dd37878a9`. It changed only QA docs and evidence JSON, so the evaluated application code is unchanged from `fb3b6a7`.

## Fresh-clone check

A clean `git clone` of `development` at `fb3b6a7` was built and run with the documented commands:

- `.\mvnw.cmd clean verify` exited 0.
- `python -m unittest -q test_evaluate_dataset test_evaluate_existing test_validate_submission_xml` ran 32 tests: OK (1 skipped).
- The CLI table example printed `1 → 2`, `2 → -1`, `3 → 3`.
- `python validate_submission_xml.py dataset --manifest datasets/new/manifest.json` passed.
- `python validate_dataset.py` validated 32 cases.
- `python scripts/verify_release.py --jar target/line-tracker.jar --java <runtime>/bin/java.exe --code-revision fb3b6a7... --existing-zip <private>/EvaluationDataset.zip --output target/qa-evidence` exited 0. All 14 steps ran; the two default 4m existing-data profiles were reported as `resource-limited`, matching the incomplete runs above.

The clone used the public repository and the private benchmark from its local path; the benchmark archive was not copied into the repository.

## Commands

```text
python evaluate_dataset.py datasets/new/manifest.json \
  --jar target/line-tracker.jar \
  --java <runtime>/bin/java.exe \
  --code-revision fb3b6a78374efa7ef5df4b016cd45137db8db4ca \
  --settings '{"max_lcs_cells":4000000}' \
  --split development --output docs/qa/task5/new-development-baseline.json
```

Add `--advanced` for the advanced matcher. Use `--split test` for the reserved partition and `datasets/development/manifest.json` for fixtures. The provided benchmark is scored with:

```text
python evaluate_existing.py <private>/EvaluationDataset.zip \
  --jar target/line-tracker.jar \
  --java <runtime>/bin/java.exe \
  --code-revision fb3b6a78374efa7ef5df4b016cd45137db8db4ca \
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

Verification is **partially recorded**. The tracker in [QA_VERIFICATION.md](QA_VERIFICATION.md) defines a required core of 13 real pairs and 190 mappings (at least two cases per member), with larger files listed as optional extended coverage. Each member must personally inspect the assigned source files and mappings and record the date, revision, corrections and ambiguities. A passing test or an earlier review is not a substitute.

I recorded six cases: `certifi-main`, `strip-bom`, `is-fullwidth-code-point`, `requests-api`, `requests-auth` and `requests-status_codes`. Those six cover 659 labeled old lines and 660 positive mappings, well above the five-pair / 50-mapping minimum on their own.

Ayden and Ali each sent a case table for their four required cases on 2026-12-08. Ayden's table covers `requests-version`, `idna-version`, `is-plain-obj` and `is-docker` at `38cd2ba` (55 labeled old lines, 54 positive mappings, one unmatched old line). He confirmed on 2026-12-20 that he personally reviewed those four cases at `d4e7c174`, with no corrections or unresolved ambiguities, so I marked his four rows verified. Ali's table covers `urllib3-version`, `escape-string-regexp`, `is-path-inside` and `is-obj` at `fb3b6a7` (35 labeled old lines, 30 positive mappings, five unmatched old lines). He confirmed in chat on 2026-12-20 that he personally checked the same four cases at `d4e7c174`; the four case directories match `fb3b6a7` byte-for-byte, and he reported no additional corrections or ambiguities, so I marked his four rows verified. Ayden also confirmed on 2026-12-20 that he personally reviewed Aadi's three core cases, `flask-main`, `is-unicode-supported` and `path-exists` (44 positive mappings), with no issues reported and no revision specified. I record that as additional coverage under Ayden's name, not as Aadi's sign-off. Aadi has not sent a record. The dataset is therefore not yet human-verified by all four members and #35 cannot close.

## Submission XML cross-check

QA owns an independent check that never edits the submission or the canonical labels:

```text
python validate_submission_xml.py dataset --manifest datasets/new/manifest.json
```

It reads `dataset/<case-id>/expected.xml`, enforces the #31 schema (one-based values, `new=-1` only on its own row, no duplicate pairs, plain file names, in-range lines), compares source bytes by hash, and requires every labeled old line's complete target set to match the canonical JSON, including splits and deletions. Extra or missing case directories are reported.

Result on merged `development` `fb3b6a7`: **PASS**. Checked 25 submission cases, 5,044 labeled old lines and 4,994 positive mappings; every canonical JSON target set matches. The structural validator also passed all 32 cases (25 real pairs plus 7 synthetic fixtures). This proves schema, bounds, byte integrity, and label equivalence; it does not by itself establish semantic correctness or teammate verification.

## Display check

The integrated CLI and desktop must show every old line in ascending order with its new target(s) or `-1`.

CLI on merged `development` `fb3b6a7`:

- `datasets/development/insert-delete`: baseline `--format table` prints `1 → 2`, `2 → -1`, `3 → 3`, matching `expected.json` (old 2 deleted; new 1 and 4 added).
- `datasets/development/split-wrap`: advanced `--format table` prints `1 → 1`, `1 → 2`, `2 → 3`, so the split repeats the old line and does not also appear deleted.

Desktop on merged `development` `fb3b6a7`: the list shows every old line, source text, split groups, selection highlights and empty/error states. Unmatched old lines now render `-1` instead of an em dash. I ran the real-window smoke runner against `docs/qa/task5/gui-smoke-fb3b6a7.json`; it passed 84 checks and exited 0. The command used the local JavaFX libraries with the evaluated JAR:

```text
java --module-path <javafx-libs> --add-modules javafx.controls \
  -cp target/line-tracker.jar edu.comp3110.linetracker.ComparisonApp \
  --smoke-test docs/qa/task5/gui-smoke-fb3b6a7.json
```

## Remaining work in #35

- Collect Aadi's personal verification record and update the tracker. His row is still pending; Ayden's, Ali's and my rows are verified.
- PR #47 is merged; the evidence and display check are complete on `fb3b6a7`, whose application code is unchanged at `d4e7c174`. Keep #35 open until the remaining verification rows are recorded and this tracker update is reviewed.

— Mujtaba
