"""Synthetic path-only provenance tests; no private path literals are published."""
import json
import tempfile
import unittest
from pathlib import Path

from src.verified_path_redaction import (classify_historical_blob, inventory, manifest_entry,
                                        redact, sha256, structure, verify_entry)


class VerifiedRedactionTests(unittest.TestCase):
    def prefix(self, drive="C", sep=chr(92)):
        parts = ["Users", "amir"] if drive == "C" else ["code"]
        return (drive + ":" + sep + sep.join(parts)).encode()

    def fixture(self, folder, suffix=".txt"):
        root, backup = Path(folder) / "root", Path(folder) / "originals"
        root.mkdir()
        backup.mkdir()
        name = "sample" + suffix
        original = b"already <ROOT>; " + self.prefix() + b"/file\r\n" + self.prefix("H", "/")
        current, _ = redact(original)
        (backup / name).write_bytes(original)
        (root / name).write_bytes(current)
        return root, backup, manifest_entry(name, original, current), original

    def test_exact_inverse_preserves_preexisting_token_and_newline(self):
        with tempfile.TemporaryDirectory() as folder:
            root, backup, entry, original = self.fixture(folder)
            self.assertEqual(verify_entry(root, backup, entry), sha256(original))

    def test_json_escaped_and_forward_separators_remain_valid(self):
        for sep in ("/", chr(92), chr(92) * 2):
            with self.subTest(separator_length=len(sep)):
                data = json.dumps({"source": self.prefix(sep=sep).decode() + "/tail"}).encode()
                after, count = redact(data)
                self.assertEqual(count, 1)
                self.assertEqual(structure(data, "sample.json"), structure(after, "sample.json"))
                self.assertEqual(json.loads(after)["source"], "<ROOT>/tail")

    def test_nonprefix_bytes_are_rejected_even_with_forged_after_hash(self):
        with tempfile.TemporaryDirectory() as folder:
            root, backup, entry, _ = self.fixture(folder)
            path = root / entry["path"]
            path.write_bytes(path.read_bytes().replace(b"file", b"edited"))
            entry["sha256_after"] = sha256(path.read_bytes())
            entry["bytes_after"] = path.stat().st_size
            with self.assertRaises(ValueError):
                verify_entry(root, backup, entry)

    def test_newline_change_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root, backup, entry, _ = self.fixture(folder)
            path = root / entry["path"]
            path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n"))
            with self.assertRaises(ValueError):
                verify_entry(root, backup, entry)

    def test_missing_or_tampered_backup_is_not_accepted(self):
        with tempfile.TemporaryDirectory() as folder:
            root, backup, entry, _ = self.fixture(folder)
            with self.assertRaises(ValueError):
                verify_entry(root, None, entry)
            (backup / entry["path"]).write_bytes(b"not the original")
            with self.assertRaises(ValueError):
                verify_entry(root, backup, entry)

    def test_binary_is_never_accepted(self):
        data = self.prefix() + b"\0binary"
        after, _ = redact(data)
        with self.assertRaises(ValueError):
            manifest_entry("sample.bin", data, after)
        with self.assertRaises(ValueError):
            manifest_entry("sample.pdf", self.prefix(), b"<ROOT>")

    def test_csv_and_jsonl_records_are_preserved(self):
        csv = b'key,source\r\n1,"' + self.prefix() + b'\nsecond line"\r\n'
        after, _ = redact(csv)
        entry = manifest_entry("sample.csv", csv, after)
        self.assertEqual(entry["structure_before_and_after"]["rows_including_header"], 2)
        jl = json.dumps({"source": self.prefix().decode()}).encode() + b"\n{}\n"
        after, _ = redact(jl)
        self.assertEqual(manifest_entry("sample.jsonl", jl, after)
                         ["structure_before_and_after"]["records"], 2)

    def test_incorrect_replacement_count_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root, backup, entry, _ = self.fixture(folder)
            entry["replacements"] += 1
            with self.assertRaises(ValueError):
                verify_entry(root, backup, entry)

    def test_historical_nonredaction_edit_remains_unresolved(self):
        with tempfile.TemporaryDirectory() as folder:
            root, backup, entry, original = self.fixture(folder)
            verified = {entry["path"]: verify_entry(root, backup, entry)}
            result = inventory(root, {entry["path"]: sha256(b"older different content")}, verified)
            self.assertEqual(result["unresolved"], [entry["path"]])
            self.assertFalse(result["verified_redactions"])
            result = inventory(root, {entry["path"]: sha256(original)}, verified)
            self.assertEqual(result["verified_redactions"], [entry["path"]])

    def test_path_escape_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root, backup, entry, _ = self.fixture(folder)
            entry["path"] = "../outside.txt"
            with self.assertRaises(ValueError):
                verify_entry(root, backup, entry)

    def test_historical_exact_is_not_called_normalized(self):
        data = b"one\r\ntwo\r\n"
        self.assertEqual(classify_historical_blob("sample.txt", data, sha256(data)), "exact")

    def test_historical_line_endings_need_the_reference_hash(self):
        original = b"one\r\ntwo\r\n"
        staged = original.replace(b"\r\n", b"\n")
        self.assertEqual(classify_historical_blob("sample.txt", staged, sha256(original)),
                         "line-ending-only")
        self.assertEqual(classify_historical_blob("sample.txt", staged + b"edited", sha256(original)),
                         "unresolved")

    def test_historical_redaction_and_newlines_need_private_inverse(self):
        with tempfile.TemporaryDirectory() as folder:
            root, backup, entry, original = self.fixture(folder)
            # Use an all-CRLF historical fixture, independent of worktree conversion.
            original = original.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            after, _ = redact(original)
            (backup / entry["path"]).write_bytes(original)
            entry = manifest_entry(entry["path"], original, after)
            staged = after.replace(b"\r\n", b"\n")
            self.assertEqual(classify_historical_blob(entry["path"], staged, sha256(original),
                                                     entry, backup),
                             "verified redaction + line-ending")
            self.assertEqual(classify_historical_blob(entry["path"], staged, sha256(original),
                                                     entry, None), "unresolved")

    def test_historical_direct_redaction_is_independent_of_newlines(self):
        with tempfile.TemporaryDirectory() as folder:
            root, backup, entry, original = self.fixture(folder)
            data = (root / entry["path"]).read_bytes()
            self.assertEqual(classify_historical_blob(entry["path"], data, sha256(original),
                                                     entry, backup), "verified redaction")

    def test_absent_historical_private_file_is_not_silently_exempted(self):
        self.assertEqual(classify_historical_blob("sealed/key.json", None, sha256(b"{}")),
                         "unresolved")

    def test_binary_newline_comparison_cannot_create_match(self):
        self.assertEqual(classify_historical_blob("sample.pdf", b"x\ny", sha256(b"x\r\ny")),
                         "unresolved")

    def test_staged_content_edit_is_not_accepted_by_redaction_hash(self):
        with tempfile.TemporaryDirectory() as folder:
            root, backup, entry, original = self.fixture(folder)
            staged = (root / entry["path"]).read_bytes() + b"more"
            self.assertEqual(classify_historical_blob(entry["path"], staged, sha256(original),
                                                     entry, backup), "unresolved")


if __name__ == "__main__":
    unittest.main()
