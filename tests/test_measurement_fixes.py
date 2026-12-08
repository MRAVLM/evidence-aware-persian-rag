"""Synthetic arithmetic regressions; semantic text labels only from a human DEV CSV."""
import csv
import os
import sys
import unittest
from pathlib import Path

import numpy as np

# Run from the repository root as `python -m unittest discover -s tests`, so the
# package under test is resolved relative to this file rather than to an outer folder.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import measurement_fixes as f  # noqa: E402


class NumericTests(unittest.TestCase):
    def test_persian_output_latin_evidence(self):
        self.assertFalse(f.invented_quantity_fixed("سال ۱۹۶۰ بود [1].", "سال 1960 بود."))

    def test_arabic_output_persian_evidence(self):
        self.assertFalse(f.invented_quantity_fixed("سال ١٩٦٠ بود.", "سال ۱۹۶۰ بود."))

    def test_reference_only_is_not_quantity(self):
        self.assertFalse(f.invented_quantity_fixed("[1] [۲، ٣] [99]", "بدون عدد"))

    def test_new_number_is_still_found(self):
        self.assertTrue(f.invented_quantity_fixed("سال ۱۹۶۱ بود [2].", "سال 1960 بود."))

    def test_legacy_digit_bug_is_exposed(self):
        self.assertTrue(f.invented_quantity_legacy("سال ۱۹۶۰ بود.", "سال ۱۹۶۰ بود."))
        self.assertFalse(f.invented_quantity_fixed("سال ۱۹۶۰ بود.", "سال ۱۹۶۰ بود."))

    def test_reference_denominator_retains_invalid_refs(self):
        self.assertEqual(f.all_numeric_citations("[1] [۲، ٣] [99] [1]"), [1, 2, 3, 99, 1])


class GoldTests(unittest.TestCase):
    def test_complete_span_normalization(self):
        item = {"gold_evidence": ["doc"], "evidence_span": "سال ۱۹۶۰ كتاب"}
        chunks = [{"title": "doc", "chunk_id": "c", "text": "آغاز در سال 1960 کتاب بود"}]
        self.assertEqual(f.gold_chunks(item, chunks, "span_gold"), {"c"})

    def test_overlap_is_only_proxy(self):
        item = {"gold_evidence": ["doc"], "evidence_span": "الف ب ج د"}
        chunks = [{"title": "doc", "chunk_id": "c", "text": "الف ب سایر"}]
        self.assertEqual(f.gold_chunks(item, chunks, "span_gold"), set())
        self.assertEqual(f.gold_chunks(item, chunks, "lexical_proxy"), {"c"})

    def test_micro_macro_are_different(self):
        rows = [{"id": "a", "label": f.ANS, "is_abstention": False, "output": "[1]",
                 "hits": [{"chunk_id": "good"}]},
                {"id": "b", "label": f.ANS, "is_abstention": False, "output": "[1] [2] [9]",
                 "hits": [{"chunk_id": "bad"}, {"chunk_id": "bad"}]}]
        m = f.citation_metrics(rows, {"a": {"good"}, "b": {"good"}})
        self.assertEqual(m["micro"], 1 / 4)
        self.assertEqual(m["macro"], 1 / 2)
        self.assertEqual(m["total_citations"], 4)


class HumanBoundaryTests(unittest.TestCase):
    def test_no_label_no_strict_decision(self):
        with self.assertRaises(f.HumanInputRequired):
            f.strict_from_human("", "")

    def test_cannot_accept_missing_human_identity(self):
        for label in sorted(f.HUMAN_LABELS):
            with self.assertRaises(f.HumanInputRequired):
                f.strict_from_human(label, "")

    def test_canonical_plus_extra_is_candidate_not_label(self):
        canonical = "عبارت ثابت"
        self.assertTrue(f.canonical_candidate(canonical + ". متن اضافه", canonical))
        self.assertFalse(f.canonical_candidate(canonical, canonical))

    def test_human_dev_cases(self):
        path = os.environ.get("HUMAN_DEV_LABELS")
        if not path:
            self.skipTest("نیازمند ورودی کاربر: HUMAN_DEV_LABELS؛ هیچ برچسب انسانی جعل نشده")
        with Path(path).open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        seen = set()
        for row in rows:
            self.assertEqual(row["split"], "dev", "TEST labels cannot define detector tests")
            self.assertEqual(row["output_sha256"], f.text_hash(row["output"]))
            with self.subTest(key=row["key"]):
                result = f.strict_from_human(row["human_label"], row["annotator_id"])
                # Mapping follows the user's two supplied label names; no text heuristic.
                self.assertEqual(result, row["human_label"] == "pure_abstain")
            seen.add(row["human_label"])
        self.assertEqual(seen, f.HUMAN_LABELS, "Need human-labelled examples of BOTH classes")


class AblationTests(unittest.TestCase):
    def test_d_really_excludes_conflict(self):
        for a, b, c in f.weight_candidates("d_coverage_consistency"):
            self.assertEqual(c, 0)
            self.assertAlmostEqual(b, 1 - a)

    def test_e_includes_conflict(self):
        self.assertTrue(any(c > 0 for _, _, c in f.weight_candidates("e_full_with_conflict")))
        for weights in f.weight_candidates("e_full_with_conflict"):
            self.assertAlmostEqual(sum(weights), 1)

    def test_bootstrap_reestimates_quantile(self):
        an = np.array([[1., 2., 3., 4.], [1., 2., 3., 4.]])
        ie = np.array([[2.5, 3.5], [2.5, 3.5]])
        ia = np.array([[0, 0, 1, 1], [2, 2, 3, 3]])
        ii = np.array([[0, 1], [0, 1]])
        result = f.matched_bootstrap(an, ie, .5, ia, ii)
        self.assertNotEqual(result[0]["rethreshold_taus"][0], result[0]["rethreshold_taus"][1])
        self.assertFalse(np.array_equal(result[0]["rethreshold_uar"], result[0]["fixed_uar"]))
        np.testing.assert_array_equal(result[0]["rethreshold_uar"], result[1]["rethreshold_uar"])

    def test_ties_are_reported_not_broken(self):
        tau, _ = f.matched_threshold([1, 1, 1, 2], .5)
        self.assertGreater(np.mean(np.array([1, 1, 1, 2]) >= tau), .5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
