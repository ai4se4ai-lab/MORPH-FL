"""W7: the confirmation subject list is frozen, reproducible and disjoint from touched IDs."""

import hashlib
import json
import unittest

from experiments.revision import subjects


class SubjectTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((subjects.HERE / "confirm250.json").read_text())
        self.touched = json.loads((subjects.HERE / "touched.json").read_text())

    def test_manifest_digest_and_size(self):
        ids = self.manifest["ids"]
        self.assertEqual(len(ids), subjects.COUNT)
        self.assertEqual(len(set(ids)), subjects.COUNT)
        self.assertEqual(
            hashlib.sha256("\n".join(ids).encode()).hexdigest(), self.manifest["ids_sha256"]
        )

    def test_no_overlap_with_touched_or_pilot(self):
        ids = set(self.manifest["ids"])
        self.assertFalse(ids & set(self.touched))
        self.assertFalse(ids & set(subjects.load_subjects("pilot50")))

    def test_selection_is_reproducible_and_needs_only_id_and_repo(self):
        # Records carry only instance_id and repo: the selector cannot read labels or patches.
        records = [
            dict(instance_id=f"{repo}__{repo}-{i}", repo=f"o/{repo}")
            for repo in ("a", "b", "c")
            for i in range(10)
        ]
        excluded = {"a__a-3", "b__b-7"}
        first = subjects.select(records, excluded, count=12)
        self.assertEqual(first, subjects.select(list(reversed(records)), excluded, count=12))
        self.assertFalse(set(first) & excluded)
        self.assertEqual({r.split("__")[0] for r in first}, {"a", "b", "c"})
        with self.assertRaises(ValueError):
            subjects.select(records, excluded, count=100)


if __name__ == "__main__":
    unittest.main()
