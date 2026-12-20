# Human verification tracker — Task 5

Tracking issue: [#35](https://github.com/aydsman/comp3110-line-tracker/issues/35). Contract: [#31](https://github.com/aydsman/comp3110-line-tracker/issues/31).

Status: **complete — all four members recorded a personal verification row. Mujtaba (6 cases), Ayden (4), Ali (4) and Aadi (3) each personally checked their assigned cases; the 17 distinct pairs cover 798 labeled old lines and 788 positive mappings.**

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
| `requests-version` | development | 14 | 14 | 0 | Ayden | yes | verified |
| `flask-main` | development | 15 | 14 | 0 | Aadi | yes | verified |
| `urllib3-version` | development | 4 | 4 | 0 | Ali | yes | verified |
| `certifi-main` | development | 2 | 2 | 0 | Mujtaba | yes | verified |
| `idna-version` | development | 2 | 2 | 0 | Ayden | yes | verified |
| `is-stream-functions` | development | 28 | 24 | 0 | Aadi | extended | pending |
| `escape-string-regexp` | development | 13 | 11 | 0 | Ali | yes | verified |
| `strip-bom` | test | 14 | 14 | 0 | Mujtaba | yes | verified |
| `is-plain-obj` | test | 10 | 10 | 0 | Ayden | yes | verified |
| `is-unicode-supported` | test | 11 | 11 | 0 | Aadi | yes | verified |
| `is-path-inside` | development | 12 | 11 | 0 | Ali | yes | verified |
| `is-fullwidth-code-point` | development | 46 | 46 | 0 | Mujtaba | yes | verified |
| `is-docker` | test | 29 | 28 | 0 | Ayden | yes | verified |
| `path-exists` | test | 23 | 19 | 0 | Aadi | yes | verified |
| `is-obj` | development | 6 | 4 | 0 | Ali | yes | verified |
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
| Ayden | requests-version, idna-version, is-plain-obj, is-docker | 2026-12-20 | d4e7c1745e46a5852e99146694e2ef3dd37878a9 | none | none reported |
| Aadi | flask-main, is-unicode-supported, path-exists | 2026-12-20 | not specified | none | none reported |
| Ali | urllib3-version, escape-string-regexp, is-path-inside, is-obj | 2026-12-20 | d4e7c1745e46a5852e99146694e2ef3dd37878a9 | none | none reported |
| Mujtaba | certifi-main, strip-bom, is-fullwidth-code-point, requests-api, requests-auth, requests-status_codes | 2026-12-05 | 7842533 (manifest sha256 601ac0e3…) | none — all mappings consistent | 3 splits are formatting-only (quote style, moved comment, f-string); confirmed faithful |

I checked the six cases in my row myself against the old and new source and the canonical JSON. Ayden confirmed on 2026-12-20 that he personally reviewed his four assigned cases at `d4e7c1745e46a5852e99146694e2ef3dd37878a9` and found no issues, so I have marked his four rows verified. Ali confirmed in chat on 2026-12-20 that he personally checked his four assigned cases at `d4e7c1745e46a5852e99146694e2ef3dd37878a9`; the four case directories match the earlier `fb3b6a7` review byte-for-byte, and he reported no additional corrections or ambiguities, so I have marked his four rows verified. Aadi confirmed on 2026-12-20 that he personally checked his three assigned cases (`flask-main`, `is-unicode-supported`, `path-exists`, 49 labeled old lines / 44 positive mappings) and reported no issues; he did not specify a checked revision, so I have recorded that field as not specified and marked his three rows verified. All four members now have a recorded personal row.

## Case tables received

Ayden sent results for his four required cases on 2026-12-08 at `38cd2bae8d5cac42e96f8f639dd342c655cb4065`: `requests-version` (14 labeled old lines / 14 positive mappings), `idna-version` (2/2), `is-plain-obj` (10/10) and `is-docker` (29/28). The table totals 55 labeled old lines and 54 positive mappings and reports no corrections or unresolved ambiguities. He confirmed personally reviewing those four cases on 2026-12-20 at `d4e7c1745e46a5852e99146694e2ef3dd37878a9`, with 54 positive mappings, one unmatched old line and no corrections or unresolved ambiguities. I marked his four rows verified.

Ali sent results for his four required cases on 2026-12-08 at `fb3b6a78374efa7ef5df4b016cd45137db8db4ca`: `urllib3-version` (4/4), `escape-string-regexp` (13/11), `is-path-inside` (12/11) and `is-obj` (6/4). The table totals 35 labeled old lines and 30 positive mappings and reports no corrections or unresolved mapping ambiguities. He confirmed in chat on 2026-12-20 that he personally checked the same four cases at `d4e7c1745e46a5852e99146694e2ef3dd37878a9`; the four case directories match the earlier `fb3b6a7` review byte-for-byte, and he reported no additional corrections or ambiguities. I marked his four rows verified.

## Additional reviews

Ayden confirmed on 2026-12-20 that he also personally reviewed the three core cases assigned to Aadi: `flask-main` (15 labeled old lines / 14 positive mappings), `is-unicode-supported` (11/11) and `path-exists` (23/19), totaling 44 positive mappings. He reported no issues and did not specify a revision for this additional review. I record this under Ayden's name as additional coverage. Aadi has since recorded his own personal row for these three cases, so Ayden's review remains supplementary to Aadi's own sign-off.

## Minimums

- My six recorded cases alone contain 659 labeled old lines and 660 positive mappings, so the five-pair / 50-mapping minimum is covered on paper. Ayden's confirmed four cases add 55 labeled old lines and 54 positive mappings, Ali's confirmed four cases add 35 labeled old lines and 30 positive mappings, and Aadi's confirmed three cases add 49 labeled old lines and 44 positive mappings. All four members have now recorded a personal row.
- The required core set already provides 13 genuine changed-version pairs and 190 mappings; the numeric minimum is met, and all four members have recorded personal checks. The four personal rows cover 17 distinct pairs, 798 labeled old lines and 788 positive mappings; Ayden's additional review of Aadi's three cases is supplementary coverage.
- Extended rows are optional coverage and are not needed to clear the minimum.
- Real pairs, identical controls and synthetic fixtures stay visibly distinct.
- The submission XML cross-check passed on merged `development` `fb3b6a7` and remains unchanged after PR #47 merged at `d4e7c174`: 25 cases, 5,044 labeled old lines, 4,994 positive mappings, complete target sets match. PR #47 changed only QA docs and evidence JSON, not application code. That verifies schema and label equivalence; personal verification of the recorded labels is now complete for all four members.

— Mujtaba
