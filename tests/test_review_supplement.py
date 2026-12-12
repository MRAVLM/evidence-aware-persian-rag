"""No-model regressions for subgroup analysis and local-only validation contracts."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import review_supplement as r
from src.local_validation import InstalledOllama, messages_for, policy_pass, verdict


class SubgroupTests(unittest.TestCase):
    def test_group_is_metadata_not_score(self):
        self.assertEqual(r.ie_group({"label": r.IE, "verified_absent_terms": []}), "search_note_only")
        self.assertEqual(r.ie_group({"label": r.IE, "verified_absent_terms": ["x"]}), "absent_term_list")
        with self.assertRaises(ValueError):
            r.ie_group({"label": r.ANS})

    def test_wilson_edge_counts_are_not_zero_width(self):
        lo, hi = r.wilson(0, 52)
        self.assertAlmostEqual(lo, 0)
        self.assertGreater(hi, 0)
        lo, hi = r.wilson(52, 52)
        self.assertLess(lo, 1)
        self.assertAlmostEqual(hi, 1)

    def test_paired_identical_decisions(self):
        result = r.paired_interval([1, 0, 1], [1, 0, 1], resamples=100)
        self.assertEqual((result["difference"], result["ci_low"], result["ci_high"]), (0, 0, 0))
        self.assertEqual(result["n_questions"], 3)

    def test_refuses_to_replace_results(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "old.json"
            r.put_json(path, {"a": 1})
            with self.assertRaises(FileExistsError):
                r.put_json(path, {"a": 2})
            self.assertEqual(json.loads(path.read_text()), {"a": 1})

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            r.indexed([{"id": "a"}, {"id": "a"}])

    def test_real_subgroups_and_dev_threshold(self):
        data = r.jl(r.ROOT / "data/splits/test.jsonl")
        counts = {g: sum(d["label"] == r.IE and r.ie_group(d) == g for d in data)
                  for g in ("search_note_only", "absent_term_list")}
        self.assertEqual(counts, {"search_note_only": 52, "absent_term_list": 38})
        policy = r.fit_relevance()
        self.assertEqual(policy["trained_on"], "dev")
        self.assertAlmostEqual(policy["tau"], .6004)

    def test_judge_sample_frame_is_deduplicated(self):
        candidates = r.judge_candidates()
        self.assertEqual(len(candidates), len({(c["item"]["id"], c["output"]) for c in candidates}))
        self.assertTrue(any(len(c["sources"]) > 1 for c in candidates))

    def test_human_export_is_masked_and_unlabelled(self):
        import csv
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            r.export_human_review(out)
            for task, verdict_column in (("judge", "human_verdict"), ("dataset", "human_label")):
                with (out / f"human_review/{task}_coder1.csv").open(encoding="utf-8-sig", newline="") as stream:
                    reader = csv.DictReader(stream)
                    rows = list(reader)
                    columns = set(reader.fieldnames)
                self.assertEqual(len(rows), 50)
                self.assertFalse(columns & {"id", "system", "seed", "archived_verdict", "original_label", "model_suggested_label"})
                self.assertTrue(all(not row[verdict_column] and not row["annotator_id"] for row in rows))
                self.assertEqual((out / f"human_review/{task}_coder1.csv").read_bytes(),
                                 (out / f"human_review/{task}_coder2.csv").read_bytes())


class LocalValidationTests(unittest.TestCase):
    def test_remote_host_and_missing_models_never_trigger_download(self):
        with self.assertRaises(ValueError):
            InstalledOllama("https://example.com", "model")
        with patch.object(InstalledOllama, "request", return_value={"models": []}) as request:
            with self.assertRaises(ValueError):
                InstalledOllama("http://127.0.0.1:11434", "not-installed")
            request.assert_called_once_with("/api/tags")

    def test_verdict_requires_complete_valid_word(self):
        self.assertEqual(verdict("درست"), 1)
        self.assertEqual(verdict("نادرست"), 0)
        self.assertEqual(verdict("غلط."), 0)
        self.assertIsNone(verdict("درست نیست"))
        self.assertIsNone(verdict(""))

    def test_gate_replays_exact_S_and_checks_decision(self):
        self.assertTrue(policy_pass({"id": "q", "gate": {"S": .75, "tau": .75, "passed": True}}))
        with self.assertRaises(ValueError):
            policy_pass({"id": "q", "gate": {"S": .74, "tau": .75, "passed": True}})

    def test_prompt_matches_historical_hash(self):
        import yaml
        config = yaml.safe_load((r.ROOT / "configs/config.yaml").read_text(encoding="utf-8"))
        row = r.jl(r.ROOT / "results/predictions/baseline_test_seed1.jsonl")[0]
        needed = {h["chunk_id"] for h in row["hits"]}
        corpus = {c["chunk_id"]: c for c in r.jl(r.ROOT / "data/processed/corpus.jsonl") if c["chunk_id"] in needed}
        messages = messages_for(row["question"], row["hits"], corpus, config)
        actual = hashlib.sha256(json.dumps(messages, ensure_ascii=False).encode()).hexdigest()[:16]
        self.assertEqual(actual, row["prompt_hash"])


if __name__ == "__main__":
    unittest.main()
