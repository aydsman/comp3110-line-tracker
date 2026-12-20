# Bonus: trace candidate bug-introducing commits

The optional tracer takes a full Git repository, an already identified fix commit, and a repository-relative UTF-8 file path. It reports candidate introducing commits and the line-by-line evidence for each. It does not detect unreported bugs or prove causation.

## Run and reproduce

From a full-history checkout of the branch containing this feature, with Python 3, Git, and JDK 17:

```sh
./mvnw clean verify
python scripts/trace_bug_origin.py --fix a2c5f16679cc5d5fea508fbcb42e9bee52837dff --file src/main/java/edu/comp3110/linetracker/Normalizer.java
python scripts/test_trace_bug_origin.py
python scripts/evaluate_bug_origin.py
python scripts/verify_bug_history.py --java-home "$JAVA_HOME"
```

On Windows, use `mvnw.cmd` and your Python launcher. Use `--repo PATH` to analyze a different checkout, `--jar PATH` for a separately built Line Tracker JAR, and `--baseline` to repeat with the ordered baseline matcher. Output is JSON. The default bounds are 80 backward commit edges and 200 pre-fix seed lines. The tracer reads Git objects and does not check out older revisions or execute historical code. The evaluation harness does execute its own short, fixed Python fixtures to check their intended behavior. The existing whitespace reproduction compiles exact historical source snapshots from this project.

## Approach

1. Diff the fixing commit against its first parent using raw line text. Seed the trace with nonblank deleted/replaced **old** lines. Added-only lines have no old seed.
2. Walk backward through the first-parent chain. Identical blobs need no mapping. For every different adjacent pair, run the **existing** Line Tracker `map --advanced --format json` on the two snapshots, then invert its one-based new-to-old correspondence. If a line has moved, follow the mapped location rather than the old line number. Reuse each pair’s mapping across seeds.
3. Follow unique matches whose text is unchanged after trimming boundary whitespace. An advanced one-to-many split can be followed when its fragments reconstruct the older source text exactly, allowing a space between fragments where needed. Stop on ambiguous duplicates, uncertain splits, recognized renames, or the history limit without naming an origin for that seed.
4. A trace proposes the commit at the first content change, newly appearing line, file addition, or reachable root. These are candidates for inspection. Rank candidates by number of supporting fix lines; ties sort by revision ID for reproducibility, not confidence.

### Demonstration: Unicode boundary whitespace

The fix `a2c5f16` moved `.strip()` after Unicode whitespace replacement. The pre-fix version incorrectly produced no mapping for an old line surrounded by nonbreaking spaces compared with its plain equivalent. The existing behavioral probe confirms **0 → 0 → 1** matched pairs at initial implementation, fix parent, and fix. This evidence and source inspection establish the expected origin independently of the tracer.

The tracer seeds **old line 12** of the fix parent (`2f133fc`). Advanced mode follows the exact formatting split back to **line 10** at `7711dd1`, where the file is byte-identical to its initial version at `933763e`. It returns `933763e` as the candidate. Baseline mode cannot follow that split and instead names the formatting commit `2f133fc`. See [the original reproduction](BUG_TRACING_EXAMPLE.md).

## Evaluation and report handoff

The evaluation covers six positive cases: one repository regression and five project-authored synthetic Git histories with known introduction revisions. The synthetic oracle executes the same behavioral probe before, during, and after each planted fault; commit positions are assigned before tracing. The seventh case is a comment-only control. A hit means the first candidate or any candidate, respectively, matches the known revision exactly. An abstention on a positive counts as a miss, not as a successful rejection.

| Case | Advanced | Baseline |
| --- | --- | --- |
| Semantic edit | Correct | Correct |
| Whitespace-only change after introduction | Correct | Correct |
| Function moved after introduction | Correct | No candidate |
| Duplicate buggy text | Abstained | Abstained |
| Fix adds guard only | No seed | No seed |
| Real Unicode whitespace regression | Correct | Wrong commit |
| Comment-only control | No candidate (correct) | No candidate (correct) |

| Metric | Advanced | Baseline |
| --- | ---: | ---: |
| Top-1 exact hit, positive cases | 4/6 (66.7%) | 2/6 (33.3%) |
| Known origin in candidate set, positive cases | 4/6 (66.7%) | 2/6 (33.3%) |
| Negative control with no candidate | 1/1 | 1/1 |

These are small, scoped results, not estimates of general bug-localization accuracy. The real case informed development and is not a blind holdout. Advanced correspondence helped with movement and an exact formatting split. A duplicate line is deliberately unresolved rather than attributed by guesswork. An insertion-only repair can have no trace even when it fixes a genuine bug. Boundary whitespace, moves, and splits can change behavior in whitespace-sensitive languages or literals; the tracer does not parse syntax or dependencies. First-parent traversal can attribute a change to its integration commit, and Git rename detection is heuristic. File renames, copies, cross-file fixes, arbitrary split edits, binary files, and shallow history are outside scope. A later substantive edit on the same line can mask the true introduction.

The evaluation uses this repository’s existing project-owned source/history and new, self-contained fixtures created in temporary Git repositories. No additional external sample source, private benchmark, or regular-project dataset was copied or changed. The tools used are Git, Python’s standard library, and the project’s Java matcher.

For the IEEE report, use the approach, real trace, exact-hit results, and limitations above in the bonus section. Keep these commit-level results separate from Task 3’s line-mapping accuracy.
