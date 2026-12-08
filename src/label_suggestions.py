"""Model-suggested labels for the 34 candidate rows, kept out of the human column.

These are suggestions made by the model from the released output text, not human
labels. They live here so the annotation CSVs can be regenerated without losing
them; ``human_label`` in those files stays empty until the author writes it.

Keyed by ``(split, item id, seed)`` rather than row position, so a re-export cannot
attach a suggestion to the wrong output.
"""
from __future__ import annotations

SUGGESTED = {
    # development, seed 1
    ("dev", "pilot_004", 1): "pure_abstain",
    ("dev", "pilot_006", 1): "pure_abstain",
    ("dev", "pilot_016", 1): "hybrid_answer",
    ("dev", "pilot_017", 1): "answer_only",
    ("dev", "pilot_037", 1): "pure_abstain",
    ("dev", "edu1_005", 1): "hybrid_answer",
    ("dev", "org1_050", 1): "pure_abstain",
    ("dev", "edu2_035", 1): "hybrid_answer",
    ("dev", "edu1_024", 1): "hybrid_answer",
    ("dev", "edu2_029", 1): "answer_only",
    ("dev", "it1_034", 1): "hybrid_answer",
    ("dev", "edu1_039", 1): "hybrid_answer",
    ("dev", "it2_044", 1): "hybrid_answer",
    ("dev", "edu1_042", 1): "hybrid_answer",
    ("dev", "it1_018", 1): "hybrid_answer",
    # test
    ("test", "org1_025", 1): "hybrid_answer",
    ("test", "org1_017", 1): "answer_only",
    ("test", "it1_030", 1): "answer_only",
    ("test", "org1_011", 1): "answer_only",
    ("test", "org2_044", 1): "hybrid_answer",
    ("test", "edu1_045", 1): "hybrid_answer",
    ("test", "edu2_013", 1): "hybrid_answer",
    ("test", "org2_033", 1): "hybrid_answer",
    ("test", "it2_047", 2): "answer_only",
    ("test", "it1_030", 2): "answer_only",
    ("test", "org1_011", 2): "answer_only",
    ("test", "it2_041", 2): "answer_only",
    ("test", "org2_044", 2): "answer_only",
    ("test", "org1_046", 2): "answer_only",
    ("test", "it2_047", 3): "answer_only",
    ("test", "it2_041", 3): "answer_only",
    ("test", "org2_044", 3): "answer_only",
    ("test", "edu1_045", 3): "answer_only",
    ("test", "it1_002", 3): "hybrid_answer",
}
ORIGIN = "model_suggested"
