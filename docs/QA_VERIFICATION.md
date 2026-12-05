# Human verification tracker — Task 5

Tracking issue: [#35](https://github.com/aydsman/comp3110-line-tracker/issues/35). Contract: [#31](https://github.com/aydsman/comp3110-line-tracker/issues/31).

Status: **pending — no personal verification recorded yet.**

#31 requires every teammate to inspect a share of the real file pairs and expected mappings personally. An agent review, a passing test or an earlier AI-assisted review is not a substitute. Do not change a row to `verified` unless the named person actually opened the source files and checked the mappings.

## How to verify an assigned case

1. Open the old and new files and `expected.json` under `datasets/new/`.
2. Check every mapping row against the source text: one-based old/new numbers, moved and edited lines, and complete split targets.
3. Check every unmatched old line is in `deleted` and every unmatched new line is in `added`.
4. Record the date, the checked revision, any correction, and any remaining ambiguity.
5. If a mapping is wrong, open a correction in the same branch rather than editing the expected answer silently.

## Case assignments

Twenty-five real pairs: 20 development, 5 reserved test. Fixtures and identical controls are not counted as changed-version pairs.

| Case | Partition | Old lines | Positive mappings | Split groups | Assigned verifier | Status |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `requests-version` | development | 14 | 14 | 0 | Ayden | pending |
| `flask-main` | development | 15 | 14 | 0 | Aadi | pending |
| `urllib3-version` | development | 4 | 4 | 0 | Ali | pending |
| `certifi-main` | development | 2 | 2 | 0 | Mujtaba | pending |
| `idna-version` | development | 2 | 2 | 0 | Ayden | pending |
| `is-stream-functions` | development | 28 | 24 | 0 | Aadi | pending |
| `escape-string-regexp` | development | 13 | 11 | 0 | Ali | pending |
| `strip-bom` | test | 14 | 14 | 0 | Mujtaba | pending |
| `is-plain-obj` | test | 10 | 10 | 0 | Ayden | pending |
| `is-unicode-supported` | test | 11 | 11 | 0 | Aadi | pending |
| `is-path-inside` | development | 12 | 11 | 0 | Ali | pending |
| `is-fullwidth-code-point` | development | 46 | 46 | 0 | Mujtaba | pending |
| `is-docker` | test | 29 | 28 | 0 | Ayden | pending |
| `path-exists` | test | 23 | 19 | 0 | Aadi | pending |
| `is-obj` | development | 6 | 4 | 0 | Ali | pending |
| `requests-api` | development | 159 | 157 | 0 | Mujtaba | pending |
| `requests-hooks` | development | 34 | 32 | 0 | Ayden | pending |
| `requests-sessions` | development | 831 | 831 | 0 | Aadi | pending |
| `requests-models` | development | 1035 | 1034 | 0 | Ali | pending |
| `requests-auth` | development | 315 | 315 | 0 | Mujtaba | pending |
| `requests-structures` | development | 99 | 99 | 0 | Ayden | pending |
| `requests-adapters` | development | 584 | 537 | 0 | Aadi | pending |
| `requests-utils` | development | 1086 | 1088 | 1 | Ali | pending |
| `requests-status_codes` | development | 123 | 126 | 4 | Mujtaba | pending |
| `requests-cookies` | development | 549 | 561 | 10 | Ayden | pending |

Positive mapping counts can exceed old-line counts because a split contributes one pair per new fragment.

## Member sign-off

| Member | Cases checked | Date | Checked revision | Corrections | Ambiguities |
| --- | --- | --- | --- | --- | --- |
| Ayden | pending | | | | |
| Aadi | pending | | | | |
| Ali | pending | | | | |
| Mujtaba | pending | | | | |

## Minimums

- At least five genuine changed-version pairs and at least 50 human-verified ground-truth mappings must be recorded before the submission dataset is called verified.
- Real pairs, identical controls and synthetic fixtures stay visibly distinct.
- The submission XML cross-check against these verified labels is part of #35 and depends on the `dataset/` export from #34.
