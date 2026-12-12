"""Manuscript text and release-redaction regressions, with no generation."""
import json
import unittest

from src.check_live_alignment import ROOT, abstract_text
from src.redact_artifact_paths import PRIVATE, redact


class LiveAlignmentTests(unittest.TestCase):
    def test_abstract_limit_and_retained_rates(self):
        tex = (ROOT / "paper/paper_en_ieee.tex").read_text(encoding="utf-8")
        abstract = abstract_text(tex)
        self.assertLessEqual(len(abstract.split()), 240)
        for value in ("0.996", "0.896", "0.178", "1.000", "0.959", "0.689",
                      "0.51", "0.956", "0.222", "0.398", "2076"):
            self.assertIn(value, abstract)

    def test_rounding_sentence_moved_without_duplication(self):
        tex = (ROOT / "paper/paper_en_ieee.tex").read_text(encoding="utf-8")
        footnote = tex.split(r"\parbox{\textwidth}", 1)[1].split(r"\end{table*}", 1)[0]
        self.assertIn("rounding coincidence", footnote)
        self.assertEqual(tex.count("rounding coincidence"), 1)

    def test_json_path_redaction_preserves_measurement_values(self):
        data = {"source": str(ROOT / "results/measurement.json"), "latency": 0.3983, "gpu": 2076}
        raw = json.dumps(data).encode("utf-8")
        changed = redact(raw)
        self.assertFalse(PRIVATE.search(changed))
        loaded = json.loads(changed)
        self.assertEqual(loaded["latency"], data["latency"])
        self.assertEqual(loaded["gpu"], data["gpu"])
        self.assertTrue(loaded["source"].startswith("<ROOT>"))

    def test_forward_slash_path_redaction(self):
        raw = (ROOT.as_posix() + "/results/example.txt").encode("utf-8")
        self.assertEqual(redact(raw), b"<ROOT>/results/example.txt")


if __name__ == "__main__":
    unittest.main()
