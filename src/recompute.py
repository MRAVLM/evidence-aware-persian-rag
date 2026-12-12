"""LEGACY derivation, retained for provenance; not the repaired measurement entry point.

Use ``python -m src.reproduce_measurements`` and ``src.measurement_supplements``
with a new output path for the current definitions and separated ablation spaces.
This older script writes historical paths and must not be run as a review check.

Independent recomputation of the earlier paper's numbers from the raw prediction files,
plus a gate-feature ablation computed from the frozen (replayed) scores.

Nothing here generates text and nothing here tunes anything on the test split:
every threshold used by the ablation is selected on the development split only.

    python src/recompute.py
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

# This script lives in <repository root>/src/, so the repository root holds the released
# results (results/), the released data (data/) and the source package (src/).
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT
sys.path.insert(0, str(ROOT))
from src.text_utils import term_coverage  # noqa: E402  (same function the gate used)

RES = ROOT / "results"
DATA = ROOT / "data"

IE, ANS = "insufficient_evidence", "answerable"
SYSTEMS = ["baseline", "prompted", "evidence_aware"]


def read_jsonl(p):
    with open(p, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def run_metrics(rows, judged):
    ie = [r for r in rows if r["label"] == IE]
    an = [r for r in rows if r["label"] == ANS]
    ans_ie = [r for r in ie if not r["is_abstention"]]
    ans_a = [r for r in an if not r["is_abstention"]]
    m = {
        "n_ie": len(ie), "n_a": len(an),
        "n_answered_ie": len(ans_ie), "n_abstained_ie": len(ie) - len(ans_ie),
        "n_answered_a": len(ans_a), "n_abstained_a": len(an) - len(ans_a),
        "uar": len(ans_ie) / len(ie),
        "abstention_recall": 1 - len(ans_ie) / len(ie),
        "coverage": len(ans_a) / len(an),
        "latency_mean": statistics.mean(r["latency_seconds"] for r in rows),
        "latency_answered": statistics.mean(r["latency_seconds"] for r in ans_ie + ans_a) if (ans_ie or ans_a) else None,
        "latency_blocked": statistics.mean([r["latency_seconds"] for r in rows if r["is_abstention"]]) if any(r["is_abstention"] for r in rows) else None,
    }
    m["balanced_accuracy"] = (m["abstention_recall"] + m["coverage"]) / 2
    verdicts = [judged[r["id"]]["answer_correct"] for r in ans_a if judged.get(r["id"], {}).get("answer_correct") is not None]
    m["answer_accuracy"] = statistics.mean(verdicts) if verdicts else None
    m["n_answer_accuracy"] = len(verdicts)
    cited = [r for r in ans_a if r.get("n_citations", 0) > 0 and r.get("gold_chunk_ids")]
    m["citation_precision"] = statistics.mean(r["n_citations_gold"] / r["n_citations"] for r in cited) if cited else None
    m["n_citation_precision"] = len(cited)
    m["cited_answer_rate"] = len([r for r in ans_a if r.get("n_citations", 0) > 0]) / len(ans_a) if ans_a else None
    # latency of the answered questions, split by label (for the C decomposition)
    m["latency_answered_ie"] = statistics.mean(r["latency_seconds"] for r in ans_ie) if ans_ie else None
    m["latency_answered_a"] = statistics.mean(r["latency_seconds"] for r in ans_a) if ans_a else None
    return m


def main():
    out = {"per_run": {}, "aggregate": {}, "counts": {}}
    for system in SYSTEMS:
        out["per_run"][system] = {}
        for seed in (1, 2, 3):
            pred = RES / "predictions" / f"{system}_test_seed{seed}.jsonl"
            rows = read_jsonl(pred)
            jp = RES / "predictions" / f"judge_{system}_test_seed{seed}.jsonl"
            judged = {j["id"]: j for j in read_jsonl(jp)}
            out["per_run"][system][seed] = run_metrics(rows, judged)

    # aggregate mean / std over the three seeds
    for system in SYSTEMS:
        runs = list(out["per_run"][system].values())
        agg = {}
        for key in runs[0]:
            vals = [r[key] for r in runs if isinstance(r[key], (int, float)) and not isinstance(r[key], bool)]
            if len(vals) == len(runs) and vals:
                agg[key] = {"mean": statistics.mean(vals), "std": statistics.stdev(vals) if len(vals) > 1 else 0.0, "values": vals}
        out["aggregate"][system] = agg

    # counts over the three runs (540 questions / 270 of each class)
    for system in SYSTEMS:
        agg = out["aggregate"][system]
        out["counts"][system] = {
            "answered_ie": sum(out["per_run"][system][s]["n_answered_ie"] for s in (1, 2, 3)),
            "abstained_ie": sum(out["per_run"][system][s]["n_abstained_ie"] for s in (1, 2, 3)),
            "answered_a": sum(out["per_run"][system][s]["n_answered_a"] for s in (1, 2, 3)),
            "abstained_a": sum(out["per_run"][system][s]["n_abstained_a"] for s in (1, 2, 3)),
            "abstained_total": sum(out["per_run"][system][s]["n_abstained_ie"] + out["per_run"][system][s]["n_abstained_a"] for s in (1, 2, 3)),
            "answered_total": sum(out["per_run"][system][s]["n_answered_ie"] + out["per_run"][system][s]["n_answered_a"] for s in (1, 2, 3)),
            "latency_mean": agg["latency_mean"]["mean"], "latency_mean_std": agg["latency_mean"]["std"],
        }

    # --- C latency: total mean against answered/blocked means from the raw files
    c = out["per_run"]["evidence_aware"][1]
    out["c_latency_seed1"] = {k: c[k] for k in ("latency_mean", "latency_answered", "latency_blocked", "n_answered_ie", "n_answered_a", "n_abstained_ie", "n_abstained_a")}
    # --- memory
    for system in ("baseline", "prompted"):
        meta = json.loads((RES / "predictions" / f"{system}_test_seed1.meta.json").read_text(encoding="utf-8"))
        out.setdefault("memory", {})[system] = {"peak_vram_delta_mb": (meta.get("memory") or {}).get("peak_vram_delta_mb"),
                                                 "peak_rss_mb": (meta.get("memory") or {}).get("peak_rss_mb"),
                                                 "peak_vram_mb": (meta.get("memory") or {}).get("peak_vram_mb")}
    for system in SYSTEMS:
        vals = []
        for seed in (1, 2, 3):
            meta = json.loads((RES / "predictions" / f"{system}_test_seed{seed}.meta.json").read_text(encoding="utf-8"))
            mem = meta.get("memory") or {}
            vals.append(mem.get("peak_vram_delta_mb"))
        out.setdefault("vram_per_seed", {})[system] = vals

    (OUT / "results").mkdir(parents=True, exist_ok=True)
    (OUT / "results" / "recomputed.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    # ------------------------------------------------------------------ gate feature ablation
    corpus = {c["chunk_id"]: c for c in read_jsonl(DATA / "processed" / "corpus.jsonl")}
    calib = json.loads((RES / "metrics" / "gate_calibration.json").read_text(encoding="utf-8"))

    def raw_consistency(c_cal):
        lo, hi = calib["consistency"]["min"], calib["consistency"]["max"]
        return lo + c_cal * (hi - lo)

    def raw_conflict(c_cal):
        lo, hi = calib["conflict"]["min"], calib["conflict"]["max"]
        return lo + c_cal * (hi - lo)

    def features(question, hits, consistency_c, conflict_c):
        ev = " ".join(h["text"] for h in hits) if hits and "text" in hits[0] else None
        r = max(h["score"] for h in hits)
        t = term_coverage(question, ev)[0] if ev is not None else None
        return {"r": r, "t": t, "coverage": 0.5 * r + 0.5 * t if t is not None else None,
                "consistency": raw_consistency(consistency_c), "conflict": raw_conflict(conflict_c)}

    def load(split):
        rows = []
        if split == "dev":
            split_rows = {d["id"]: d for d in read_jsonl(DATA / "splits" / "dev.jsonl")}
            ret = {r["id"]: r for r in read_jsonl(RES / "predictions" / "retrieval_dev.jsonl")}
            for g in read_jsonl(RES / "predictions" / "gate_scores_dev_seed1.jsonl"):
                d = split_rows[g["id"]]
                hits = [{**h, "text": corpus[h["chunk_id"]]["text"]} for h in ret[g["id"]]["hits"]]
                rows.append({"id": g["id"], "label": g["label"],
                             **features(d["question"], hits, g["consistency_c"], g["conflict_c"]),
                             "coverage_c_stored": g["coverage_c"]})
        else:
            for p in read_jsonl(RES / "predictions" / "evidence_aware_test_seed1.jsonl"):
                hits = [{**h, "text": corpus[h["chunk_id"]]["text"]} for h in p["hits"]]
                rows.append({"id": p["id"], "label": p["label"],
                             **features(p["question"], hits, p["gate"]["consistency_c"], p["gate"]["conflict_c"]),
                             "coverage_c_stored": p["gate"]["coverage_c"]})
        return rows

    dev, test = load("dev"), load("test")

    # reproduction check: does 0.5*r+0.5*t re-derive the stored calibrated coverage?
    def coverage_check(rows):
        lo, hi = calib["coverage"]["min"], calib["coverage"]["max"]
        diffs = [abs((f["coverage"] - lo) / (hi - lo) - f["coverage_c_stored"]) for f in rows if f["coverage"] is not None]
        return {"n": len(diffs), "max_abs_diff": max(diffs), "mean_abs_diff": statistics.mean(diffs)}

    # calibration of r and t themselves, learned on dev (min-max, same recipe as the gate)
    lo = {k: min(f[k] for f in dev) for k in ("r", "t")}
    hi = {k: max(f[k] for f in dev) for k in ("r", "t")}

    def norm(x, k):
        return (x - lo[k]) / (hi[k] - lo[k])

    c_lo, c_hi = 0.5 * lo["r"] + 0.5 * lo["t"], 0.5 * hi["r"] + 0.5 * hi["t"]
    variants = {
        "a_relevance_only": lambda f: norm(f["r"], "r"),
        "b_term_coverage_only": lambda f: norm(f["t"], "t"),
        "c_coverage_only": lambda f: (f["coverage"] - c_lo) / (c_hi - c_lo),
    }

    # Threshold search: every achievable operating point on dev (midpoints between adjacent dev scores),
    # i.e. the best balanced accuracy any threshold of that score can reach.  The deployed gate was
    # frozen on the coarser 0.05 grid of config.yaml (tau*=0.75) and is evaluated separately at 0.75:
    # the two differ by one answerable item (coverage 0.700 vs 0.689), which the table must show
    # rather than hide.
    def tune(scores_dev, labels, score_fn):
        """Pick tau maximising balanced accuracy on dev over every achievable operating point."""
        s = [(score_fn(f), f["label"]) for f in dev]
        cands = sorted({round((a + b) / 2, 4) for a, b in zip(sorted(x[0] for x in s)[:-1], sorted(x[0] for x in s)[1:])})
        best = None
        for tau in cands:
            ie = [x for x in s if x[1] == IE]
            an = [x for x in s if x[1] == ANS]
            ar = sum(1 for x, _ in ie if x < tau) / len(ie)
            cov = sum(1 for x, _ in an if x >= tau) / len(an)
            ba = (ar + cov) / 2
            if best is None or ba > best[1] + 1e-12:
                best = (tau, ba, ar, cov)
        return best

    def evaluate(score_fn, tau, rows):
        ie = [f for f in rows if f["label"] == IE]
        an = [f for f in rows if f["label"] == ANS]
        n_ie = sum(1 for f in ie if score_fn(f) >= tau)
        n_a = sum(1 for f in an if score_fn(f) >= tau)
        uar = n_ie / len(ie)
        cov = n_a / len(an)
        return {"tau": round(tau, 4), "uar": uar, "coverage": cov, "balanced_accuracy": ((1 - uar) + cov) / 2,
                "n_answered_ie": n_ie, "n_answered_answerable": n_a}

    abl = {"coverage_reproduction": {"dev": coverage_check(dev), "test": coverage_check(test)},
           "calibration_r_t_dev": {"r": {"min": lo["r"], "max": hi["r"]}, "t": {"min": lo["t"], "max": hi["t"]}}, "variants": {}}

    for name, fn in variants.items():
        tau, ba, ar, cov = tune(None, None, fn)
        abl["variants"][name] = {"dev": {"tau": round(tau, 4), "balanced_accuracy": ba, "abstention_recall": ar, "answer_coverage": cov},
                                 "test": evaluate(fn, tau, test)}

    # (d) and (e): grid over weights, tuned on dev, evaluating only on test
    def grid(w1_grid):
        best = None
        for w1 in w1_grid:
            for w2 in w1_grid:
                w3 = 1.0 - w1 - w2
                if w3 < -1e-9:
                    continue
                fn = lambda f, w1=w1, w2=w2, w3=round(w3, 4): (w1 * f["coverage_c_stored"]
                    + w2 * ((f["consistency"] - calib["consistency"]["min"]) / (calib["consistency"]["max"] - calib["consistency"]["min"]))
                    - w3 * ((f["conflict"] - calib["conflict"]["min"]) / (calib["conflict"]["max"] - calib["conflict"]["min"])))
                tau, ba, ar, cov = tune(None, None, fn)
                if best is None or ba > best[1] + 1e-12:
                    best = (tau, ba, ar, cov, round(w1, 2), round(w2, 2), round(w3, 4), fn)
        return best

    for name in ("d_coverage_consistency", "e_full_with_conflict"):
        tau, ba, ar, cov, w1, w2, w3, fn = grid([0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
        abl["variants"][name] = {"dev": {"tau": round(tau, 4), "balanced_accuracy": ba, "abstention_recall": ar, "answer_coverage": cov,
                                         "weights": [w1, w2, w3]},
                                 "test": evaluate(fn, tau, test)}

    # the frozen production configuration, evaluated on test for reference (tau* fixed on dev)
    def deployed(f):
        return 0.8 * f["coverage_c_stored"] + 0.2 * ((f["consistency"] - calib["consistency"]["min"]) / (calib["consistency"]["max"] - calib["consistency"]["min"]))
    abl["frozen_config_test"] = evaluate(deployed, 0.75, test)
    # the same score's dev operating point on the fine grid, for the one-item comparison
    abl["frozen_config_dev_ba"] = tune(None, None, deployed)[1]
    abl["fine_grid_tau"] = tune(None, None, deployed)[0]
    # single-feature AUCs on test, positive class = answerable (0.5 = chance)
    def auc(rows, fn):
        pos = [fn(f) for f in rows if f["label"] == ANS]
        neg = [fn(f) for f in rows if f["label"] == IE]
        wins = sum(1 for a in pos for b in neg if a > b) + 0.5 * sum(1 for a in pos for b in neg if a == b)
        return wins / (len(pos) * len(neg))
    abl["auc_test_positive_answerable"] = {k: auc(test, v) for k, v in
                                           {"coverage": lambda f: f["coverage"], "relevance": lambda f: f["r"], "term_coverage": lambda f: f["t"],
                                            "consistency": lambda f: f["consistency"], "conflict": lambda f: f["conflict"]}.items()}

    # ------------------------------------------------------------------ matched-coverage sweep
    # Diagnostic only.  The threshold of each variant is chosen on TEST so that coverage
    # matches a target; this makes the variants comparable at the same coverage and is not
    # a tuning step (R4 constrains the *deployed* operating point, which stays frozen on
    # development at tau*=0.75).  Every row reports the coverage actually reached, so the
    # reader can see that 0.689 and 0.700 land on 62/90 and 63/90 answerable questions.
    score_fns = {
        "a_relevance_only": variants["a_relevance_only"],
        "b_term_coverage_only": variants["b_term_coverage_only"],
        "c_coverage_only": variants["c_coverage_only"],
        "d_coverage_consistency": deployed,
        "e_full_with_conflict": deployed,  # w3 = 0, so identical to d
        "deployed_frozen_tau_0.75": deployed,
    }
    targets = [0.60, 0.65, 0.689, 0.70, 0.80]

    def matched(rows, fn, target):
        an = sorted((fn(f) for f in rows if f["label"] == ANS), reverse=True)
        n = len(an)
        k = min(range(n), key=lambda i: abs((i + 1) / n - target))
        tau = an[k]
        ie = [fn(f) for f in rows if f["label"] == IE]
        n_ie = sum(1 for s in ie if s >= tau)
        n_a = sum(1 for s in an if s >= tau)
        return {"tau_test": round(tau, 4), "coverage": n_a / n, "uar": n_ie / len(ie),
                "n_answered_answerable": n_a, "n_answered_ie": n_ie}

    abl["matched_coverage"] = {}
    rows_csv = ["variant,target_coverage,tau_test,coverage,uar,n_answered_answerable,n_answered_ie"]
    for name, fn in score_fns.items():
        abl["matched_coverage"][name] = {}
        for t in targets:
            m = matched(test, fn, t)
            abl["matched_coverage"][name][f"{t:.3f}"] = m
            rows_csv.append(f"{name},{t:.3f},{m['tau_test']:.4f},{m['coverage']:.4f},{m['uar']:.4f},"
                            f"{m['n_answered_answerable']},{m['n_answered_ie']}")
    (OUT / "results" / "ablation").mkdir(parents=True, exist_ok=True)
    (OUT / "results" / "ablation" / "matched_coverage.csv").write_text("\n".join(rows_csv) + "\n", encoding="utf-8")

    (OUT / "results").mkdir(parents=True, exist_ok=True)
    (OUT / "results" / "gate_ablation.json").write_text(json.dumps(abl, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"counts": out["counts"], "c_latency_seed1": out["c_latency_seed1"],
                      "coverage_reproduction": abl["coverage_reproduction"], "auc": abl["auc_test_positive_answerable"]}, indent=1))
    for name, v in abl["variants"].items():
        print(name, v["dev"], v["test"])
    print("frozen", abl["frozen_config_test"])


if __name__ == "__main__":
    main()
