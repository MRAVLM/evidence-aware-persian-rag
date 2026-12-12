"""Read-only regressions against archived arithmetic, never semantic labels."""
import unittest

from src.final_revision_audit import (ROOT, citation_summary, context_summary, curve_summary,
                                     strict_summary, taxonomy_summary)


class FinalRevisionTests(unittest.TestCase):
    def test_lowest_threshold_counts_are_per_seed(self):
        result = curve_summary()
        self.assertEqual([r["answered_ie"] for r in result["per_seed"]], [84, 85, 85])
        self.assertEqual([r["refused_ie"] for r in result["per_seed"]], [6, 5, 5])
        self.assertEqual([r["gate_blocked_ie"] for r in result["per_seed"]], [5, 5, 5])

    def test_lowest_threshold_mean_is_not_five_over_ninety(self):
        result = curve_summary()
        self.assertAlmostEqual(result["mean_uar"], 254 / 270)
        self.assertEqual(result["mean_coverage"], 1)

    def test_canonical_count_excludes_five_other_changes(self):
        result = strict_summary()
        self.assertEqual(result["canonical_plus_content"], 19)
        self.assertEqual(result["changed_instances"], 24)
        self.assertEqual(result["deltas"]["uar"]["changed_instances"], 16)
        self.assertEqual(result["deltas"]["coverage"]["changed_instances"], 8)
        self.assertEqual(result["changed_detector_counts"], {"canonical": 19, "fuzzy": 4, "lenient": 1})

    def test_citation_tie_is_rounded_not_exact(self):
        result = citation_summary()
        b = result["systems"]["prompted"]["mean_micro"]
        c = result["systems"]["evidence_aware"]["mean_micro"]
        self.assertNotEqual(b, c)
        self.assertEqual(round(b, 4), round(c, 4))
        self.assertEqual(result["C_equal_A_bytes"], result["accepted_C_outputs"])

    @unittest.skipUnless((ROOT.parent / "results" / "_archive_cpu_llamacpp" / "predictions"
                          / "prompted_test_seed1.jsonl").is_file(), "External CPU archive not present")
    def test_cpu_archive_uses_same_test_questions(self):
        result = context_summary()
        self.assertEqual(result["split"], "test")
        self.assertEqual(result["n"], 180)
        self.assertTrue(result["questions_labels_equal_GPU_test"])
        self.assertEqual(result["metrics"]["answered_ie"], 55)
        self.assertEqual(result["metrics"]["answered_answerable"], 62)

    def test_taxonomy_totals_include_unflagged(self):
        systems = taxonomy_summary()["systems"]
        self.assertEqual([s["total"] for s in systems.values()], [540, 540, 540])
        self.assertEqual([s["no_primary_error"] for s in systems.values()], [40, 82, 243])


if __name__ == "__main__":
    unittest.main()
