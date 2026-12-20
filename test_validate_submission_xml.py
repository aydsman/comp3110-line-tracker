import tempfile
import unittest
from pathlib import Path

from validate_submission_xml import check_collection

OLD = "alpha\nbeta\ngamma\ndelta\n"
NEW = "alpha\nBETA\ngamma\ndelta\n"
EXPECTED = {
    "schema_version": 1,
    "matches": [
        {"old_lines": [1], "new_lines": [1], "kind": "unchanged"},
        {"old_lines": [2], "new_lines": [2], "kind": "modified"},
        {"old_lines": [3], "new_lines": [3, 4], "kind": "split"},
    ],
    "deleted": [4],
    "added": [],
}
ROWS = [
    '<mapping old="1" new="1"/>',
    '<mapping old="2" new="2"/>',
    '<mapping old="3" new="3"/>',
    '<mapping old="3" new="4"/>',
    '<mapping old="4" new="-1"/>',
]


def write_tree(root, rows=ROWS, old=OLD, new=NEW, root_attributes='old="old.txt" new="new.txt"'):
    canonical = root / "datasets"
    submission = root / "dataset" / "demo"
    canonical.mkdir(parents=True)
    submission.mkdir(parents=True)
    manifest = [{"id": "demo", "old": "old.txt", "new": "new.txt", "expected": "expected.json"}]
    (canonical / "manifest.json").write_text(__import__("json").dumps(manifest), encoding="utf-8")
    for directory in (canonical, submission):
        (directory / "old.txt").write_text(old, encoding="utf-8")
        (directory / "new.txt").write_text(new, encoding="utf-8")
    (canonical / "expected.json").write_text(__import__("json").dumps(EXPECTED), encoding="utf-8")
    (submission / "expected.xml").write_text(
        f"<lineMappings {root_attributes}>\n  " + "\n  ".join(rows) + "\n</lineMappings>\n", encoding="utf-8")
    return canonical / "manifest.json", root / "dataset"


class SubmissionXmlTests(unittest.TestCase):
    def check(self, **changes):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        manifest, dataset = write_tree(root, **changes)
        return check_collection(dataset, manifest)

    def test_valid_collection_matches_split_and_deletion_targets(self):
        result = self.check()
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["labeled_old_lines"], 4)
        self.assertEqual(result["positive_mappings"], 4)
        self.assertEqual(result["checked"][0]["targets"][3], {3, 4})
        self.assertEqual(result["checked"][0]["targets"][4], set())

    def test_duplicate_pair_is_rejected(self):
        result = self.check(rows=ROWS + ['<mapping old="1" new="1"/>'])
        self.assertIn("duplicate mapping", result["problems"][0])

    def test_deletion_cannot_combine_with_a_positive_target(self):
        result = self.check(rows=ROWS + ['<mapping old="4" new="2"/>'])
        self.assertIn("combines new=-1", result["problems"][0])

    def test_missing_old_line_is_rejected(self):
        result = self.check(rows=ROWS[:-1])
        self.assertIn("labeled old lines differ", result["problems"][0])

    def test_wrong_split_target_is_rejected(self):
        result = self.check(rows=ROWS[:3] + ['<mapping old="3" new="1"/>', ROWS[4]])
        self.assertIn("target sets differ", result["problems"][0])

    def test_partial_split_is_rejected(self):
        result = self.check(rows=ROWS[:3] + [ROWS[4]])
        self.assertIn("target sets differ", result["problems"][0])

    def test_changed_source_bytes_are_rejected(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        manifest, dataset = write_tree(root)
        (dataset / "demo" / "new.txt").write_text("alpha\nBETA\ngamma\nDELTA\n", encoding="utf-8")
        result = check_collection(dataset, manifest)
        self.assertIn("bytes differ", result["problems"][0])

    def test_out_of_range_target_is_rejected(self):
        result = self.check(rows=ROWS[:3] + ['<mapping old="3" new="9"/>', ROWS[4]])
        self.assertIn("outside the", result["problems"][0])

    def test_path_in_file_attribute_is_rejected(self):
        result = self.check(root_attributes='old="sub/old.txt" new="new.txt"')
        self.assertIn("plain file name", result["problems"][0])

    def test_renamed_source_files_with_identical_bytes_are_accepted(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        manifest, dataset = write_tree(root, root_attributes='old="base.py" new="head.py"')
        submission = dataset / "demo"
        (submission / "old.txt").rename(submission / "base.py")
        (submission / "new.txt").rename(submission / "head.py")
        result = check_collection(dataset, manifest)
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["checked"][0]["labeled_old_lines"], 4)

    def test_missing_case_directory_is_reported(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        manifest, dataset = write_tree(root)
        (dataset / "demo" / "expected.xml").unlink()
        result = check_collection(dataset, manifest)
        self.assertIn("missing", result["problems"][0])

    def test_extra_submission_case_is_reported(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        manifest, dataset = write_tree(root)
        extra = dataset / "unknown"
        extra.mkdir()
        (extra / "expected.xml").write_text("<lineMappings/>", encoding="utf-8")
        result = check_collection(dataset, manifest)
        self.assertIn("without a canonical case", result["problems"][0])


if __name__ == "__main__":
    unittest.main()
