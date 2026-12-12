"""Pure-function regressions for the separate Ollama live-evaluation path."""
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import live_end_to_end as live  # noqa: E402


class LiveGateTests(unittest.TestCase):
    def test_raw_features_use_live_vectors_and_cue_sentences(self):
        vectors = np.asarray([[1.0, 0.0], [0.0, 1.0]])
        feat = live.raw_features(
            "آسمان آبی",
            ["آسمان آبی است اما ابر نیست.", "این سند دربارهٔ هوا است."],
            vectors,
            np.asarray([1.0, 0.0]),
        )
        self.assertEqual(feat["relevance"], 1.0)
        self.assertEqual(feat["consistency"], 0.0)
        self.assertEqual(feat["conflict"], 0.5)
        self.assertIn("coverage", feat)

    def test_dev_fit_is_explicit_and_test_independent(self):
        features = [
            {"coverage": 0.1, "consistency": 0.2, "conflict": 0.0},
            {"coverage": 0.9, "consistency": 0.8, "conflict": 0.0},
            {"coverage": 0.2, "consistency": 0.1, "conflict": 0.8},
            {"coverage": 0.8, "consistency": 0.9, "conflict": 0.1},
        ]
        labels = [live.IE, live.ANS, live.IE, live.ANS]
        calibration, fitted = live.fit_gate(features, labels)
        self.assertEqual(fitted["fit_on"], "dev")
        self.assertEqual(fitted["n_dev"], 4)
        self.assertEqual(calibration["coverage"], {"min": 0.1, "max": 0.9})
        self.assertIn("tie_break", fitted)

    def test_topk_returns_descending_cosine(self):
        matrix = np.asarray([[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0]])
        hits = live.topk(np.asarray([1.0, 0.0]), matrix, ["a", "b", "c"], 2)
        self.assertEqual([h["chunk_id"] for h in hits], ["a", "b"])
        self.assertGreaterEqual(hits[0]["score"], hits[1]["score"])


if __name__ == "__main__":
    unittest.main()
