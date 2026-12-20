"""Focused safety and history-boundary checks for the optional CLI."""

from pathlib import Path
import json
import os
import sys
import tempfile
import unittest

from evaluate_bug_origin import BAD, FILE, GOOD, HELPERS, fixture
from trace_bug_origin import History, run, source_lines, trace

ROOT = Path(__file__).resolve().parents[1]
JAR = ROOT / "target/line-tracker.jar"
JAVA = os.environ.get("LINE_TRACKER_JAVA", "java")


class TraceTest(unittest.TestCase):
    def test_source_line_endings_match_java(self):
        self.assertEqual(source_lines("a\r\n\nb\rc\u2028d\n".encode()),
                         ["a", "", "b", "c\u2028d"])
        self.assertEqual(source_lines(b""), [])
        with self.assertRaisesRegex(ValueError, "binary"):
            source_lines(b"a\x00b")

    def test_history_limit_abstains_and_cli_crosses_shift(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder)
            initial, origin, _, fix = fixture(repo, [("base", GOOD), ("bug", BAD),
                                                       ("shift", HELPERS + BAD),
                                                       ("fix", HELPERS + GOOD)])
            history = History(repo, FILE, JAR, JAVA)
            self.assertEqual(trace(history, fix, 1)["traces"][0]["reason"], "history_limit")
            result = json.loads(run([sys.executable, str(ROOT / "scripts/trace_bug_origin.py"),
                                     "--repo", str(repo), "--java", JAVA, "--jar", str(JAR),
                                     "--file", FILE, "--fix", fix], repo))
            self.assertEqual(result["candidates"][0]["revision"], origin)
            self.assertNotEqual(initial, origin)
            self.assertGreater(len(result["traces"][0]["hops"]), 0)
            self.assertEqual(run(["git", "status", "--porcelain"], repo), b"")

    def test_rename_boundary_is_not_an_introduction(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder)
            fixture(repo, [("old path has bug", BAD)])
            run(["git", "mv", "--", FILE, "new.py"], repo)

            def commit(message):
                run(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                     "-c", "commit.gpgSign=false", "commit", "-qm", message], repo)

            commit("rename")
            (repo / "new.py").write_text(GOOD, encoding="utf-8")
            run(["git", "add", "--", "new.py"], repo)
            commit("fix")
            report = trace(History(repo, "new.py", JAR, JAVA), "HEAD")
            self.assertEqual(report["candidates"], [])
            self.assertEqual(report["traces"][0]["reason"], "rename_not_followed")


if __name__ == "__main__":
    unittest.main()
