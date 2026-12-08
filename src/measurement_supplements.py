"""Complete variant coverage and record the code identity, without replacing tables."""
import argparse
from pathlib import Path

import numpy as np

from . import measurement_fixes as f
from .reproduce_measurements import (BOOT, DEFAULT_OUT, PROJECT, REV, RNG_SEED, TARGETS, jl, js,
                                     markdown_table, put_csv, put_json, sha)
from .text_utils import term_coverage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    out = args.out
    lock = js(out / "ablation_dev_lock.json")
    corpus = {c["chunk_id"]: c["text"] for c in jl(REV / "data/processed/corpus.jsonl")}
    rows = jl(REV / "results/predictions/evidence_aware_test_seed1.jsonl")
    rlo, rhi = lock["r_t_bounds_dev"]["r"]
    tlo, thi = lock["r_t_bounds_dev"]["t"]
    relevance = np.array([(max(h["score"] for h in r["hits"]) - rlo) / (rhi - rlo) for r in rows])
    term = np.array([(term_coverage(r["question"], " ".join(corpus[h["chunk_id"]] for h in r["hits"]))[0] - tlo)
                     / (thi - tlo) for r in rows])
    labels = np.array([r["label"] for r in rows])
    an = np.array([s[labels == f.ANS] for s in (relevance, term)])
    ie = np.array([s[labels == f.IE] for s in (relevance, term)])
    rng = np.random.default_rng(RNG_SEED)
    ia = rng.integers(0, an.shape[1], (BOOT, an.shape[1]))
    ii = rng.integers(0, ie.shape[1], (BOOT, ie.shape[1]))
    estimates, contrasts = [], []
    for target in TARGETS:
        reference, value = f.matched_bootstrap(an, ie, target, ia, ii)
        for kind in ("rethreshold", "fixed"):
            lo, hi = np.percentile(value[f"{kind}_uar"], [2.5, 97.5])
            clo, chi = np.percentile(value[f"{kind}_coverage"], [2.5, 97.5])
            estimates.append({"variant": "term_coverage_only", "target": target, "estimand": kind,
                "tau_point": value["tau"], "achieved_coverage": value["point_coverage"],
                "uar": value["point_uar"], "uar_ci_low": lo, "uar_ci_high": hi,
                "coverage_ci_low": clo, "coverage_ci_high": chi, "resamples": BOOT})
            delta = reference[f"{kind}_uar"] - value[f"{kind}_uar"]
            dlo, dhi = np.percentile(delta, [2.5, 97.5])
            contrasts.append({"comparison": "UAR(relevance_only)-UAR(term_coverage_only)", "target": target,
                "estimand": kind, "difference": reference["point_uar"] - value["point_uar"],
                "ci_low": dlo, "ci_high": dhi, "resamples": BOOT})
    put_csv(out / "matched_coverage_term_coverage.csv", estimates)
    put_csv(out / "matched_coverage_term_paired.csv", contrasts)
    files = [p for p in (REV / "src").glob("*.py")] + list((REV / "tests").glob("*.py"))
    files += [PROJECT / "config.yaml", PROJECT / "scripts/test_abstention_detector.py"]
    put_json(out / "code_and_configuration_sha256.json", {str(p.relative_to(PROJECT)).replace("\\", "/"): sha(p)
                                                          for p in sorted(files)})
    print(markdown_table(["variant", "target", "estimand", "achieved_coverage", "uar", "uar_ci_low", "uar_ci_high"], estimates))
    print(f"code_and_configuration_sha256 entries={len(files)}")


if __name__ == "__main__":
    main()
