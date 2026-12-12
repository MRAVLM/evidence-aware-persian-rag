"""LEGACY conditional bootstrap, retained for provenance, not current paper intervals.

Use ``python -m src.reproduce_measurements`` with a new output path for the
stratified, rethresholded analysis. This script writes historical result paths.

Paired bootstrap for the earlier matched-coverage comparison of unsupported-answer rate.

Both scores are evaluated on the same 180 test items.  The operating point of each
score is the threshold that accepts exactly k answerable items (k = 62 or 63 of 90,
i.e. coverage 0.689 or 0.700), which is rank-based and therefore independent of any
min-max rescaling.  We resample the 180 items with replacement and recompute the
difference in UAR, giving a CI for "the gate is better than relevance alone".

These thresholds are diagnostic; the deployed operating point stays frozen on
development at tau*=0.75.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

# This script lives in <repository root>/src/; everything it reads sits under that root.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.text_utils import term_coverage  # noqa: E402

RES = ROOT / "results"
DATA = ROOT / "data"
OUT = ROOT
IE = "insufficient_evidence"


def read_jsonl(p):
    with open(p, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


corpus = {c["chunk_id"]: c for c in read_jsonl(DATA / "processed" / "corpus.jsonl")}

rows = []
for p in read_jsonl(RES / "predictions" / "evidence_aware_test_seed1.jsonl"):
    hits = [{**h, "text": corpus[h["chunk_id"]]["text"]} for h in p["hits"]]
    ev = " ".join(h["text"] for h in hits)
    rows.append({
        "label": p["label"],
        "rel": max(h["score"] for h in hits),
        "gate": p["gate"]["S"],
    })

an = [q for q in rows if q["label"] != IE]
ie = [q for q in rows if q["label"] == IE]
print(f"items: {len(rows)} total, {len(an)} answerable, {len(ie)} IE")


def decide(score_key, k):
    """Threshold = k-th largest answerable score; returns per-item IE-hit flags."""
    s = sorted((q[score_key] for q in an), reverse=True)
    tau = s[k - 1]
    hits = [1 if (q["label"] == IE and q[score_key] >= tau) else 0 for q in rows]
    return tau, hits


results = {}
for cov, k in ((0.689, 62), (0.700, 63)):
    tr, rel_hits = decide("rel", k)
    tg, gat_hits = decide("gate", k)
    ur, ug = sum(rel_hits) / len(ie), sum(gat_hits) / len(ie)
    print(f"\ncoverage {cov:.3f} (k={k})")
    print(f"  tau relevance {tr:.4f} -> UAR {ur:.4f} ({sum(rel_hits)} of {len(ie)} IE answered)")
    print(f"  tau gate      {tg:.4f} -> UAR {ug:.4f} ({sum(gat_hits)} of {len(ie)} IE answered)")
    print(f"  difference    {ur - ug:+.4f} = {sum(rel_hits) - sum(gat_hits)} items of {len(ie)}")

    rng = random.Random(0)
    n = len(rows)
    is_ie = [1 if q["label"] == IE else 0 for q in rows]
    diffs = []
    for _ in range(10000):
        idx = [rng.randrange(n) for _ in range(n)]
        m = sum(is_ie[i] for i in idx)
        if m == 0:
            continue
        diffs.append(sum(rel_hits[i] for i in idx) / m - sum(gat_hits[i] for i in idx) / m)
    diffs.sort()
    lo, hi = diffs[int(0.025 * len(diffs))], diffs[int(0.975 * len(diffs))]
    print(f"  paired bootstrap 95% CI [{lo:+.4f}, {hi:+.4f}], excludes 0: {lo > 0 or hi < 0}")

    results[f"{cov:.3f}"] = {
        "k_answerable": k,
        "tau_relevance": round(tr, 4), "tau_gate": round(tg, 4),
        "uar_relevance": ur, "uar_gate": ug,
        "diff": ur - ug, "diff_items_of_90": sum(rel_hits) - sum(gat_hits),
        "ci95": [lo, hi], "excludes_zero": bool(lo > 0 or hi < 0),
        "resamples": len(diffs),
    }

(OUT / "results" / "ablation").mkdir(parents=True, exist_ok=True)
(OUT / "results" / "ablation" / "matched_bootstrap.json").write_text(
    json.dumps(results, indent=2), encoding="utf-8")
print("\nwrote results/ablation/matched_bootstrap.json")
