"""Synthetic byte and authorization boundaries for historical staged CSV proofs."""
import tempfile
import unittest
from pathlib import Path

from src.authorized_edit_audit import (EXCLUDED, apply_cells, classify, git_lf,
                                       recover_layout, reverse_cells)
from src.verified_path_redaction import sha256


class AuthorizedEditTests(unittest.TestCase):
    def fixture(self, folder):
        name = "results/measurement_revision_v1/annotation/dev_all_systems_review.csv"
        original = (b'key,split,output,human_label,model_suggested_label\r\n'
                    b'dev:prompted:1:pilot_004,dev,"line1\r\nline2\nend",pure_abstain,pure_abstain\r\n')
        change = {"key": "dev:prompted:1:pilot_004", "column": "human_label",
                  "before": "pure_abstain", "after": ""}
        planned = apply_cells(original, [change])
        index = git_lf(planned)
        path = Path(folder) / name
        path.parent.mkdir(parents=True)
        path.write_bytes(original)
        entry = {"path": name, "kind": "authorized cell edit", "sha256_original": sha256(original),
                 "sha256_index": sha256(index), "changed_cells": [change]}
        return name, original, index, entry

    def test_mixed_newlines_recovered_only_from_exact_template(self):
        original = b"a\r\nb\nc\r\nd"
        self.assertEqual(recover_layout(git_lf(original), original), original)
        with self.assertRaises(ValueError):
            recover_layout(b"a\nb\nchanged\nd", original)

    def test_authorized_cell_inverse_and_field_newlines(self):
        with tempfile.TemporaryDirectory() as folder:
            name, original, index, entry = self.fixture(folder)
            self.assertEqual(classify(name, index, sha256(original), entry, None, folder),
                             "authorized cell edit")
            planned = apply_cells(original, entry["changed_cells"])
            reverse_cells(recover_layout(index, planned), original, entry["changed_cells"])

    def test_forged_hash_does_not_authorize_extra_cell(self):
        with tempfile.TemporaryDirectory() as folder:
            name, original, index, entry = self.fixture(folder)
            edited = index.replace(b"line2", b"edited")
            entry["sha256_index"] = sha256(edited)
            self.assertEqual(classify(name, edited, sha256(original), entry, None, folder), "unresolved")

    def test_test_human_label_cannot_be_cleared(self):
        original = b"key,split,human_label\ntest:prompted:1:org2_044,test,pure_abstain\n"
        change = {"key": "test:prompted:1:org2_044", "column": "human_label",
                  "before": "pure_abstain", "after": ""}
        with self.assertRaises(ValueError):
            apply_cells(original, [change])

    def test_only_two_specific_suggestion_destinations(self):
        original = b"key,split,model_suggested_label\ndev:prompted:1:org1_050,dev,hybrid_answer\n"
        change = {"key": "dev:prompted:1:org1_050", "column": "model_suggested_label",
                  "before": "hybrid_answer", "after": "pure_abstain"}
        self.assertIn(b",pure_abstain", apply_cells(original, [change]))
        change["after"] = "answer_only"
        with self.assertRaises(ValueError):
            apply_cells(original, [change])

    def test_duplicate_or_wrong_before_cell_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            _, original, _, entry = self.fixture(folder)
            changes = entry["changed_cells"]
            with self.assertRaises(ValueError):
                apply_cells(original, changes + changes)
            changes[0]["before"] = "answer_only"
            with self.assertRaises(ValueError):
                apply_cells(original, changes)

    def test_private_key_exclusion_requires_absence_and_original_hash(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / EXCLUDED
            path.parent.mkdir(parents=True)
            path.write_bytes(b"{}\n")
            entry = {"path": EXCLUDED, "kind": "excluded by design", "sha256_original": sha256(b"{}\n"),
                     "sha256_index": None, "changed_cells": []}
            self.assertEqual(classify(EXCLUDED, None, entry["sha256_original"], entry, None, folder),
                             "excluded by design")
            self.assertEqual(classify(EXCLUDED, b"{}\n", entry["sha256_original"], entry, None, folder),
                             "unresolved")

    def test_updated_ledger_is_not_a_general_exemption(self):
        with tempfile.TemporaryDirectory() as folder:
            name, original, _, _ = self.fixture(folder)
            entry = {"path": name, "kind": "updated ledger", "sha256_original": sha256(original),
                     "sha256_index": sha256(b"anything"), "changed_cells": []}
            self.assertEqual(classify(name, b"anything", sha256(original), entry, None, folder), "unresolved")

    def test_missing_backup_fails_for_cell_proof(self):
        with tempfile.TemporaryDirectory() as folder:
            name, original, index, entry = self.fixture(folder)
            with self.assertRaises(ValueError):
                classify(name, index, sha256(original), entry, None, None)


if __name__ == "__main__":
    unittest.main()
