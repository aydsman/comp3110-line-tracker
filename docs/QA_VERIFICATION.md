# Human verification tracker — Task 5

Tracking issue: [#35](https://github.com/aydsman/comp3110-line-tracker/issues/35). Contract: [#31](https://github.com/aydsman/comp3110-line-tracker/issues/31).

Status: **in progress — I verified six cases; Ayden and Ali sent case tables on 2026-12-08 but their personal sign-off is still pending; Aadi has not recorded a row.**

#31 requires every teammate to inspect a share of the real file pairs and expected mappings personally. A passing test or an earlier review is not a substitute. Do not change a row to `verified` unless the named person actually opened the source files and checked the mappings.

## How to verify an assigned case

1. Open the old and new files and `expected.json` under `datasets/new/`.
2. Check every mapping row against the source text: one-based old/new numbers, moved and edited lines, and complete split targets.
3. Check every unmatched old line is in `deleted` and every unmatched new line is in `added`.
4. Record the date, the checked revision, any correction, and any remaining ambiguity.
5. If a mapping is wrong, open a correction in the same branch rather than editing the expected answer silently.

## Case assignments

Twenty-five real pairs: 20 development, 5 reserved test. Fixtures and identical controls are not counted as changed-version pairs.

The **required** rows form the core verification set: 13 genuine changed-version pairs and 190 ground-truth mappings, which clears the #31 minimum of five pairs and 50 mappings even if no extended row is reached. Every member has at least two required cases. The **extended** rows are much larger files assigned for optional coverage; they are not needed for the minimum and should only be marked verified if someone actually finishes them.

Required mappings per member: Ayden 54, Aadi 44, Ali 30, Mujtaba 62.

| Case | Partition | Old lines | Positive mappings | Split groups | Assigned verifier | Required | Status |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| `requests-version` | development | 14 | 14 | 0 | Ayden | yes | pending |
| `flask-main` | development | 15 | 14 | 0 | Aadi | yes | pending |
| `urllib3-version` | development | 4 | 4 | 0 | Ali | yes | pending |
| `certifi-main` | development | 2 | 2 | 0 | Mujtaba | yes | verified |
| `idna-version` | development | 2 | 2 | 0 | Ayden | yes | pending |
| `is-stream-functions` | development | 28 | 24 | 0 | Aadi | extended | pending |
| `escape-string-regexp` | development | 13 | 11 | 0 | Ali | yes | pending |
| `strip-bom` | test | 14 | 14 | 0 | Mujtaba | yes | verified |
| `is-plain-obj` | test | 10 | 10 | 0 | Ayden | yes | pending |
| `is-unicode-supported` | test | 11 | 11 | 0 | Aadi | yes | pending |
| `is-path-inside` | development | 12 | 11 | 0 | Ali | yes | pending |
| `is-fullwidth-code-point` | development | 46 | 46 | 0 | Mujtaba | yes | verified |
| `is-docker` | test | 29 | 28 | 0 | Ayden | yes | pending |
| `path-exists` | test | 23 | 19 | 0 | Aadi | yes | pending |
| `is-obj` | development | 6 | 4 | 0 | Ali | yes | pending |
| `requests-api` | development | 159 | 157 | 0 | Mujtaba | extended | verified |
| `requests-hooks` | development | 34 | 32 | 0 | Ayden | extended | pending |
| `requests-sessions` | development | 831 | 831 | 0 | Aadi | extended | pending |
| `requests-models` | development | 1035 | 1034 | 0 | Ali | extended | pending |
| `requests-auth` | development | 315 | 315 | 0 | Mujtaba | extended | verified |
| `requests-structures` | development | 99 | 99 | 0 | Ayden | extended | pending |
| `requests-adapters` | development | 584 | 537 | 0 | Aadi | extended | pending |
| `requests-utils` | development | 1086 | 1088 | 1 | Ali | extended | pending |
| `requests-status_codes` | development | 123 | 126 | 4 | Mujtaba | extended | verified |
| `requests-cookies` | development | 549 | 561 | 10 | Ayden | extended | pending |

Positive mapping counts can exceed old-line counts because a split contributes one pair per new fragment.

## Member sign-off

| Member | Cases checked | Date | Checked revision | Corrections | Ambiguities |
| --- | --- | --- | --- | --- | --- |
| Ayden | pending | | | | |
| Aadi | pending | | | | |
| Ali | pending | | | | |
| Mujtaba | certifi-main, strip-bom, is-fullwidth-code-point, requests-api, requests-auth, requests-status_codes | 2026-12-05 | 7842533 (manifest sha256 601ac0e3…) | none — all mappings consistent | 3 splits are formatting-only (quote style, moved comment, f-string); confirmed faithful |

I checked the six cases in my row myself against the old and new source and the canonical JSON. I have not changed Ayden's or Ali's rows to `verified` for a case table alone; both messages leave the personal sign-off to the member, so those rows stay `pending` until they confirm the checks themselves.

## Case tables received

Ayden sent results for his four required cases on 2026-12-08 at `38cd2bae8d5cac42e96f8f639dd342c655cb4065`: `requests-version` (14 labeled old lines / 14 positive mappings), `idna-version` (2/2), `is-plain-obj` (10/10) and `is-docker` (29/28). The table totals 55 labeled old lines and 54 positive mappings and reports no corrections or unresolved ambiguities. His message leaves the personal sign-off to him, so his tracker row stays pending.

Ali sent results for his four required cases on 2026-12-08 at `fb3b6a78374efa7ef5df4b016cd45137db8db4ca`: `urllib3-version` (4/4), `escape-string-regexp` (13/11), `is-path-inside` (12/11) and `is-obj` (6/4). The table totals 35 labeled old lines and 30 positive mappings and reports no corrections or unresolved mapping ambiguities. His message also leaves the personal entry pending, so his tracker row stays pending.

## Minimums

- My six recorded cases alone contain 659 labeled old lines and 660 positive mappings, so the five-pair / 50-mapping minimum is covered on paper. #31 still requires the other three members to record their own personal checks.
- Ayden's and Ali's tables add 90 labeled old lines and 84 positive mappings, but they are not personal sign-offs, so the minimum is not met until all four members record their own checks.
- The required core set already provides 13 genuine changed-version pairs and 190 mappings, but the #31 minimum is only met once the four members record their personal checks.
- Extended rows are optional coverage and are not needed to clear the minimum.
- Real pairs, identical controls and synthetic fixtures stay visibly distinct.
- The submission XML cross-check passed on merged `development` `fb3b6a7`: 25 cases, 5,044 labeled old lines, 4,994 positive mappings, complete target sets match. That verifies schema and label equivalence, not the missing personal checks.

— Mujtaba
