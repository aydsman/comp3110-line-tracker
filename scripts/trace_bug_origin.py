#!/usr/bin/env python3
"""Trace changed pre-fix lines through Git with the Line Tracker CLI."""

import argparse
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from functools import lru_cache
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import tempfile


def run(args, cwd):
    result = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, timeout=90, check=False)
    if result.returncode:
        raise RuntimeError(f"{args[0]} failed ({result.returncode}): "
                           f"{result.stderr.decode('utf-8', 'replace').strip()}")
    return result.stdout


def source_lines(raw):
    # Match Files.readAllLines: CR and LF are separators, not U+2028 etc.
    if b"\x00" in raw:
        raise ValueError("binary snapshots are not supported")
    if not raw:
        return []
    lines = re.split(r"\r\n|\r|\n", raw.decode("utf-8"))
    return lines[:-1] if lines[-1] == "" else lines


class History:
    def __init__(self, repo, path, jar, java="java", advanced=True):
        if (not path or PurePosixPath(path).is_absolute()
                or any(part in ("", ".", "..") for part in path.split("/"))):
            raise ValueError("file must be a literal repository-relative path")
        self.repo, self.path = Path(repo).resolve(), path
        self.jar, self.java, self.advanced = Path(jar).resolve(), java, advanced

    def git(self, *args):
        return run(["git", "--no-replace-objects", *args], self.repo)

    def blob(self, rev):
        entry = self.git("--literal-pathspecs", "ls-tree", "--full-tree",
                         "-z", rev, "--", self.path)
        if not entry:
            return None
        meta, _, name = entry.rstrip(b"\x00").partition(b"\t")
        mode, kind, object_id = meta.decode("ascii").split()
        if name.decode("utf-8") != self.path or kind != "blob" or mode not in ("100644", "100755"):
            raise ValueError("only regular UTF-8 files are supported")
        return object_id

    def lines(self, blob):
        return source_lines(self.git("cat-file", "blob", blob))

    def renamed(self, parent, child):
        fields = self.git("diff-tree", "-r", "-M", "--no-commit-id", "--name-status",
                          "-z", parent, child).split(b"\x00")
        i = 0
        while i < len(fields) - 1:
            status = fields[i]
            if status.startswith((b"R", b"C")):
                if status.startswith(b"R") and fields[i + 2] == self.path.encode():
                    return True
                i += 3
            else:
                i += 2
        return False

    def map(self, earlier, later):
        with tempfile.TemporaryDirectory(prefix="line-tracker-trace-") as temp:
            left, right = Path(temp) / "old.txt", Path(temp) / "new.txt"
            left.write_bytes(self.git("cat-file", "blob", earlier))
            right.write_bytes(self.git("cat-file", "blob", later))
            command = [self.java, "-jar", str(self.jar), "map", str(left),
                       str(right), "--format", "json"]
            if self.advanced:
                command.append("--advanced")
            document = json.loads(run(command, self.repo))
        if document.get("schema_version") != 1:
            raise RuntimeError("unsupported Line Tracker JSON schema")
        return {line: group for group in document["matches"] for line in group["new_lines"]}


def trace(history, fix, limit=80, max_seeds=200):
    fix = history.git("rev-parse", "--verify", "--end-of-options", fix + "^{commit}").decode().strip()
    if history.git("rev-parse", "--is-shallow-repository").strip() == b"true":
        raise ValueError("use a full-history clone; a shallow boundary can look like an origin")
    chain = history.git("rev-list", "--first-parent", f"--max-count={limit + 2}", fix).decode().splitlines()
    if len(chain) < 2:
        raise ValueError("the fixing commit needs a first parent")
    blobs = lru_cache(maxsize=None)(history.blob)
    lines = lru_cache(maxsize=8)(history.lines)
    mappings = lru_cache(maxsize=8)(history.map)
    old_blob, new_blob = blobs(chain[1]), blobs(fix)
    if old_blob is None or new_blob is None:
        raise ValueError("the selected file must exist on both sides of the fixing commit")
    old, new = lines(old_blob), lines(new_blob)
    seeds = [i + 1 for tag, start, end, _, _ in
             SequenceMatcher(None, old, new, autojunk=False).get_opcodes()
             if tag in ("replace", "delete") for i in range(start, end) if old[i].strip()]
    if len(seeds) > max_seeds:
        raise ValueError(f"{len(seeds)} changed pre-fix lines exceed --max-seeds={max_seeds}")
    states = {seed: {"seed_line": seed, "line": seed, "hops": []} for seed in seeds}
    candidates = defaultdict(list)

    def stop(seed, state, rev, reason, candidate=False):
        state["reason"] = reason
        state["stop_revision"] = rev
        if candidate:
            candidates[rev].append(seed)
        del active[seed]

    active = dict(states)
    for child, parent in zip(chain[1:], chain[2:]):
        if not active:
            break
        cb, pb = blobs(child), blobs(parent)
        if pb == cb:
            continue
        if pb is None:
            rename = history.renamed(parent, child)
            for seed, state in list(active.items()):
                stop(seed, state, child, "rename_not_followed" if rename else "file_added", not rename)
            break
        before, after = lines(pb), lines(cb)
        count_before = Counter(line.strip() for line in before)
        count_after = Counter(line.strip() for line in after)
        by_new = mappings(pb, cb)
        for seed, state in list(active.items()):
            n = state["line"]
            text = after[n - 1].strip()
            group = by_new.get(n)
            if not group:
                # If the same content exists above but the matcher could not trace it,
                # fail conservatively rather than assigning the current revision.
                drops = count_before[text] > 0 or count_after[text] > 1
                stop(seed, state, child, "unresolved_mapping" if drops else "new_line", not drops)
                continue
            m = group["old_lines"][0]
            previous = before[m - 1].strip()
            fragments = [after[i - 1].strip() for i in group["new_lines"]]
            is_split = len(fragments) > 1
            # Follow a split only when the mapped fragments reconstruct the older
            # text exactly. Do not fuse adjacent identifier characters.
            glued = fragments[0]
            for fragment in fragments[1:]:
                if glued and fragment and (glued[-1].isalnum() or glued[-1] == "_") and (
                        fragment[0].isalnum() or fragment[0] == "_"):
                    glued += " "
                glued += fragment
            exact_split = is_split and previous in (glued, " ".join(fragments))
            if count_before[previous] > 1 or count_after[text] > 1:
                stop(seed, state, child, "ambiguous_duplicate")
            elif is_split and not exact_split:
                stop(seed, state, child, "unresolved_split")
            elif not is_split and text != previous:
                stop(seed, state, child, "content_changed", True)
            else:
                state["hops"].append({"from_revision": child, "from_line": n,
                                      "to_revision": parent, "to_line": m,
                                      "kind": group["kind"]})
                state["line"] = m

    for seed, state in list(active.items()):
        exhausted = len(chain) == limit + 2
        # With exactly limit + 2 commits, distinguish a real root from truncation.
        is_root = not history.git("rev-list", "--parents", "-n", "1", chain[-1]).decode().split()[1:]
        stop(seed, state, chain[-1], "history_limit" if exhausted and not is_root else "history_root",
             not exhausted or is_root)

    return {"schema_version": 1, "fix": fix, "fix_parent": chain[1], "file": history.path,
            "matcher": "advanced" if history.advanced else "baseline",
            "seed_lines": seeds, "traces": [states[s] for s in seeds],
            "candidates": [{"revision": rev, "seed_lines": support} for rev, support in
                           sorted(candidates.items(), key=lambda item: (-len(item[1]), item[0]))]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--jar", type=Path, default=Path("target/line-tracker.jar"))
    parser.add_argument("--java", default="java")
    parser.add_argument("--fix", required=True, help="Git revision of a known bug fix")
    parser.add_argument("--file", required=True, help="same repository-relative path before/after fix")
    parser.add_argument("--baseline", action="store_true", help="compare against baseline matcher")
    parser.add_argument("--max-commits", type=int, default=80)
    parser.add_argument("--max-seeds", type=int, default=200)
    args = parser.parse_args()
    if args.max_commits < 1 or args.max_seeds < 1:
        parser.error("history and seed limits must be positive")
    try:
        history = History(args.repo, args.file, args.jar, args.java, not args.baseline)
        print(json.dumps(trace(history, args.fix, args.max_commits, args.max_seeds), indent=2))
    except (RuntimeError, ValueError, OSError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f"trace failed: {exc}\n")


if __name__ == "__main__":
    main()
