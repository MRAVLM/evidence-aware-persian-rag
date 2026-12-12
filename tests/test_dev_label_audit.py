"""Synthetic byte-preservation regressions, not semantic human-label tests."""
import unittest

from src.dev_label_audit import clear_plan, field_spans, verify_clearing


class DevLabelByteTests(unittest.TestCase):
    def sample(self, ending=b"\r\n", bom=b""):
        return (bom + b"key,split,output,human_label,model_suggested_label,notes" + ending
                + b'dev:k,dev,"first\nsecond\r\n""quoted""",pure_abstain,pure_abstain,"author, note"'
                + ending + b"test:k,test,untouched,,answer_only," + ending)

    def test_only_authorised_cell_is_cleared(self):
        data = self.sample()
        after = clear_plan(data, {"dev:k"})
        result = verify_clearing(data, after, {"dev:k"})
        self.assertEqual(result["filled_before"], 1)
        self.assertEqual(result["filled_after"], 0)
        self.assertEqual(len(result["changed_cells"]), 1)
        self.assertTrue(result["all_other_bytes_identical"])

    def test_bom_and_mixed_embedded_newlines_are_preserved(self):
        data = self.sample(b"\n", b"\xef\xbb\xbf")
        after = clear_plan(data, {"dev:k"})
        self.assertEqual(after, data.replace(b",pure_abstain,pure_abstain,", b",,pure_abstain,"))

    def test_empty_final_field_without_final_newline(self):
        data = self.sample().removesuffix(b"\r\n")
        self.assertEqual(len(field_spans(data)[0][-1]), 6)
        verify_clearing(data, clear_plan(data, {"dev:k"}), {"dev:k"})

    def test_quoted_label_keeps_empty_quotes(self):
        data = self.sample().replace(b",pure_abstain,pure_abstain,", b',"pure_abstain",pure_abstain,')
        after = clear_plan(data, {"dev:k"})
        self.assertIn(b',"",pure_abstain,', after)
        verify_clearing(data, after, {"dev:k"})

    def test_other_column_mutation_is_rejected(self):
        data = self.sample()
        after = clear_plan(data, {"dev:k"}).replace(b"author, note", b"author, changed")
        with self.assertRaises(ValueError):
            verify_clearing(data, after, {"dev:k"})

    def test_newline_mutation_is_rejected(self):
        data = self.sample()
        with self.assertRaises(ValueError):
            verify_clearing(data, clear_plan(data, {"dev:k"}).replace(b"\r\n", b"\n"), {"dev:k"})

    def test_test_key_cannot_be_cleared(self):
        data = self.sample().replace(b"untouched,,answer_only", b"untouched,answer_only,answer_only")
        with self.assertRaises(ValueError):
            clear_plan(data, {"dev:k", "test:k"})

    def test_missing_or_duplicate_key_is_rejected(self):
        data = self.sample()
        with self.assertRaises(ValueError):
            clear_plan(data, {"missing"})
        duplicate = data + data.split(b"\r\n", 1)[1].split(b"test:k", 1)[0]
        with self.assertRaises(ValueError):
            clear_plan(duplicate, {"dev:k"})


if __name__ == "__main__":
    unittest.main()
