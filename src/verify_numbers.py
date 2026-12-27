"""Re-derive every headline number in the paper from the released result files.

Each row states the value the paper prints, the value recomputed here from the
archived artifacts, and PASS/FAIL.  Nothing is taken from the LaTeX source or from
earlier audit reports; only from results/ and reports/.

    python src/verify_numbers.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]   # repository root (this file lives in <root>/src/)
RES = ROOT / "results"
REP = ROOT / "reports"

rec = json.loads((RES / "recomputed.json").read_text(encoding="utf-8"))
gate = json.loads((RES / "gate_ablation.json").read_text(encoding="utf-8"))
boot = json.loads((RES / "ablation" / "matched_bootstrap.json").read_text(encoding="utf-8"))
err = json.loads((REP / "error_analysis.json").read_text(encoding="utf-8", errors="replace"))

AGG = rec["aggregate"]
SYS = {"A": "baseline", "B": "prompted", "C": "evidence_aware"}


def m(system: str, metric: str):
    v = AGG[system][metric]
    return v["mean"] if isinstance(v, dict) else v


def s(system: str, metric: str):
    v = AGG[system][metric]
    return v["std"] if isinstance(v, dict) else 0.0


rows: list[tuple[str, float, float, float]] = []  # label, paper, computed, tol


def chk(label, paper, computed, tol=0.0006):
    rows.append((label, paper, computed, tol))


# --- Phase 4: headline metrics -------------------------------------------------
chk("A UAR 0.996", 0.996, m(SYS["A"], "uar"))
chk("B UAR 0.896", 0.896, m(SYS["B"], "uar"))
chk("C UAR 0.178", 0.178, m(SYS["C"], "uar"))
chk("A coverage 1.000", 1.000, m(SYS["A"], "coverage"))
chk("B coverage 0.959", 0.959, m(SYS["B"], "coverage"))
chk("C coverage 0.689", 0.689, m(SYS["C"], "coverage"))
chk("A latency 0.95 s", 0.95, m(SYS["A"], "latency_mean"), 0.006)
chk("B latency 0.91 s", 0.91, m(SYS["B"], "latency_mean"), 0.006)
chk("C latency 0.44 s", 0.44, m(SYS["C"], "latency_mean"), 0.006)
chk("A latency sd 0.10", 0.10, s(SYS["A"], "latency_mean"), 0.006)
chk("B latency sd 0.02", 0.02, s(SYS["B"], "latency_mean"), 0.006)
chk("C latency sd 0.04", 0.04, s(SYS["C"], "latency_mean"), 0.006)

# --- memory ---------------------------------------------------------------
vram_a = [v for v in rec["vram_per_seed"]["baseline"]]
vram_b = [v for v in rec["vram_per_seed"]["prompted"]]
chk("A added VRAM 1477 MiB", 1477, sum(vram_a) / len(vram_a), 1.0)
chk("B added VRAM 1317 MiB", 1317, sum(vram_b) / len(vram_b), 1.0)
chk("A added VRAM range low 1337", 1337, min(vram_a), 1.0)
chk("A added VRAM range high 1610", 1610, max(vram_a), 1.0)
mem = rec["memory"]
chk("A absolute peak 3128 MiB", 3128, mem["baseline"]["peak_vram_mb"], 1.0)
chk("B absolute peak 2696 MiB", 2696, mem["prompted"]["peak_vram_mb"], 1.0)
chk("A process RSS 247 MiB", 247, mem["baseline"]["peak_rss_mb"], 1.0)

# --- error analysis -------------------------------------------------------
wrong = err["systems"]["evidence_aware"]["counts_total"]["wrong_abstention"]
chk("C wrong abstentions 84 over 3 seeds", 84, wrong, 0.5)
chk("C wrong abstentions per seed 28", 28, wrong / 3.0, 0.5)
chk("C wrong-abstention rate 31.1 %", 0.311, wrong / 3.0 / 90.0, 0.001)

# --- Phase 5: ablation ----------------------------------------------------
frozen = gate["frozen_config_test"]
chk("Table I C UAR (frozen tau) 0.178", 0.178, frozen["uar"], 0.0006)
chk("Table I C coverage (frozen tau) 0.689", 0.689, frozen["coverage"], 0.0006)

import csv as _csv

mc: dict[tuple[str, float], float] = {}
with open(RES / "ablation" / "matched_coverage.csv", encoding="utf-8") as fh:
    for r in _csv.DictReader(fh):
        mc[(r["variant"], round(float(r["coverage"]), 3))] = float(r["uar"])
print("matched-coverage variants in the CSV:", sorted({k[0] for k in mc}))

for label, cov, paper, variant in (
    ("TIII 0.600 relevance r only 0.156", 0.600, 0.156, "a_relevance_only"),
    ("TIII 0.644 relevance r only 0.167", 0.644, 0.167, "a_relevance_only"),
    ("TIII 0.689 relevance r only 0.211", 0.689, 0.211, "a_relevance_only"),
    ("TIII 0.700 relevance r only 0.222", 0.700, 0.222, "a_relevance_only"),
    ("TIII 0.800 relevance r only 0.278", 0.800, 0.278, "a_relevance_only"),
    ("TIII 0.600 full gate 0.122", 0.600, 0.122, "deployed_frozen_tau_0.75"),
    ("TIII 0.689 full gate 0.178", 0.689, 0.178, "deployed_frozen_tau_0.75"),
    ("TIII 0.700 full gate 0.178", 0.700, 0.178, "deployed_frozen_tau_0.75"),
    ("TIII 0.800 full gate 0.311", 0.800, 0.311, "deployed_frozen_tau_0.75"),
):
    val = mc.get((variant, cov))
    if val is None:
        print(f"MISSING matched_coverage row for {variant} at {cov}")
        continue
    chk(label, paper, val)

# --- bootstrap ------------------------------------------------------------
c07 = boot["0.700"]
chk("bootstrap diff at 0.700 = 4 items (0.0444)", 0.0444, c07["diff"], 0.0006)
lo, hi = c07["ci95"]
print("\n--- Phase 5 bootstrap, coverage 0.700 ---")
print(f"  comparison          UAR(relevance) - UAR(gate) = {c07['uar_relevance']:.4f} - "
      f"{c07['uar_gate']:.4f} = {c07['diff']:+.4f}")
print("  resampling unit     question, stratified over 90 answerable and 90 IE items")
print(f"  resamples           {c07.get('resamples')}")

# The paper prints the released paired table, which reports both estimands.
paired = {}
with open(RES / "measurement_revision_v1" / "matched_coverage_paired.csv", encoding="utf-8-sig") as fh:
    for row in _csv.DictReader(fh):
        if row["comparison"] == "UAR(relevance_only)-UAR(d_coverage_consistency)" \
                and abs(float(row["target"]) - 0.7) < 1e-9:
            paired[row["estimand"]] = (float(row["ci_low"]), float(row["ci_high"]), float(row["difference"]))
reth, fix = paired["rethresholded_matched_coverage"], paired["conditional_fixed_threshold"]
chk("paired difference at 0.700 = 4 items (0.0444)", 0.0444, reth[2], 0.0006)
chk("rethresholded interval low -0.078", -0.078, reth[0], 0.0006)
chk("rethresholded interval high +0.178", 0.178, reth[1], 0.0006)
chk("fixed-threshold interval low -0.044", -0.044, fix[0], 0.0006)
chk("fixed-threshold interval high +0.133", 0.133, fix[1], 0.0006)
print(f"  paper prints        rethresholded [{reth[0]:+.3f}, {reth[1]:+.3f}], "
      f"fixed thresholds [{fix[0]:+.3f}, {fix[1]:+.3f}]")
print(f"  includes zero       {reth[0] < 0 < reth[1] and fix[0] < 0 < fix[1]}")

# --- per-seed C-vs-B gains and seed-pair decision changes -------------------
with open(RES / "measurement_revision_v1" / "paired_C_vs_B.csv", encoding="utf-8-sig") as fh:
    gain = {int(row["seed"]): row for row in _csv.DictReader(fh)
            if row["split"] == "test" and row["metric"] == "uar_gain_B_minus_C"}
for seed, printed, lo_p, hi_p in ((1, 0.711, 0.60, 0.81), (2, 0.722, 0.62, 0.82), (3, 0.722, 0.62, 0.82)):
    chk(f"seed {seed} C-vs-B gain {printed}", printed, float(gain[seed]["difference"]), 0.0006)
    # intervals are printed to two decimals, so the tolerance is half a unit in the last place
    chk(f"seed {seed} gain interval low {lo_p}", lo_p, float(gain[seed]["ci_low"]), 0.005)
    chk(f"seed {seed} gain interval high {hi_p}", hi_p, float(gain[seed]["ci_high"]), 0.005)

with open(RES / "measurement_revision_v1" / "seed_decision_changes.csv", encoding="utf-8-sig") as fh:
    change = {(row["system"], row["seed_a"], row["seed_b"]): int(row["changed_decisions"])
              for row in _csv.DictReader(fh)}
for a, b, printed in (("1", "2", 22), ("1", "3", 25), ("2", "3", 7)):
    chk(f"B decisions changed {a}-{b} = {printed}", printed, change[("prompted", a, b)], 0.5)

# --- taxonomy counts as printed in Section V-D (span gold) -----------------
with open(RES / "measurement_revision_v1" / "taxonomy_counts.csv", encoding="utf-8-sig") as fh:
    tax = {(row["system"], row["error_type"]): row for row in _csv.DictReader(fh)}
for system, letter, cited, off, wrong in (("baseline", "A", 213, 210, 0),
                                          ("prompted", "B", 185, 178, 10),
                                          ("evidence_aware", "C", 159, 33, 81)):
    chk(f"V-D {letter} citation errors {cited}", cited,
        float(tax[(system, "citation_error")]["after_numeric_and_span_gold"]), 0.5)
    chk(f"V-D {letter} off-target answers {off}", off,
        float(tax[(system, "evidence_misjudgment")]["after_numeric_and_span_gold"]), 0.5)
    chk(f"V-D {letter} wrong abstentions {wrong}", wrong,
        float(tax[(system, "wrong_abstention")]["after_numeric_and_span_gold"]), 0.5)

# --- strict reading: the refusal must be the whole output -------------------
import re as _re
import statistics as _st
from text_utils import normalize as _norm

_CAN = "شواهد موجود برای پاسخ قطعی کافی نیست"
_CIT = _re.compile(r"\[\s*\d+(?:\s*[,،]\s*\d+)*\s*\]")
_LET = _re.compile(r"[A-Za-z\u0600-\u06FF]")


def _bare_refusal(text):
    norm = _re.sub(r"^\s*(?:پاسخ|جواب)\s*", "", _norm(text))
    canon = _norm(_CAN)
    if canon not in norm:
        return False
    return not _LET.search(_CIT.sub("", norm.replace(canon, " ", 1)))


_strict = {}
_append_refusal = 0
for _letter, _system in SYS.items():
    _uars, _covs = [], []
    for _seed in (1, 2, 3):
        _pred = [json.loads(line) for line in
                 (RES / "predictions" / f"{_system}_test_seed{_seed}.jsonl").open(encoding="utf-8") if line.strip()]
        for _row in _pred:
            _abs = _bare_refusal(_row["output"])
            if _system == "prompted" and not _abs and _norm(_CAN) in _norm(_row["output"]):
                _append_refusal += 1
            _row["is_abstention"] = _abs
        _ie = [r for r in _pred if r["label"] == "insufficient_evidence"]
        _an = [r for r in _pred if r["label"] == "answerable"]
        _uars.append(sum(not r["is_abstention"] for r in _ie) / len(_ie))
        _covs.append(sum(not r["is_abstention"] for r in _an) / len(_an))
    _strict[_letter] = (_st.mean(_uars), _st.mean(_covs), _st.stdev(_uars), _st.stdev(_covs))

chk("strict B UAR 0.956", 0.956, _strict["B"][0])
chk("strict B coverage 0.989", 0.989, _strict["B"][1])
chk("strict B coverage sd 0.019", 0.019, _strict["B"][3], 0.0006)
chk("strict A UAR 1.000", 1.000, _strict["A"][0])
chk("strict C UAR unchanged 0.178", 0.178, _strict["C"][0])
chk("strict C coverage unchanged 0.689", 0.689, _strict["C"][1])
chk("B canonical-plus-content TEST outputs 19", 19, _append_refusal, 0.5)
sys.path.insert(0, str(ROOT))
from src.final_revision_audit import curve_summary, strict_summary

_curve = curve_summary()
for _row, _answered, _refused, _uar in zip(_curve["per_seed"], (84, 85, 85), (6, 5, 5),
                                          (0.933, 0.944, 0.944)):
    _seed = _row["seed"]
    chk(f"tau=0.10 seed {_seed} answered IE {_answered}", _answered, _row["answered_ie"], 0)
    chk(f"tau=0.10 seed {_seed} refused IE {_refused}", _refused, _row["refused_ie"], 0)
    chk(f"tau=0.10 seed {_seed} UAR {_uar}", _uar, _row["uar"])
    chk(f"tau=0.10 seed {_seed} coverage 1.000", 1.000, _row["coverage"])
chk("tau=0.10 pooled answered IE 254", 254, _curve["answered_ie_pooled"], 0)
chk("tau=0.10 mean UAR 0.941", 0.941, _curve["mean_uar"])
chk("tau=0.10 mean coverage 1.000", 1.000, _curve["mean_coverage"])
with (RES / "measurement_revision_v1" / "uar_coverage_operating_curve.csv").open(encoding="utf-8-sig") as fh:
    _matched = [r for r in _csv.DictReader(fh) if float(r["tau"]) == 0.55]
chk("C UAR at nearest B coverage 0.51", 0.51, _st.mean(float(r["uar"]) for r in _matched), 0.005)
chk("C nearest B coverage 0.956", 0.956, _st.mean(float(r["coverage"]) for r in _matched))
_changes = strict_summary()
for _key, _printed in (("canonical_changes_ie", 13), ("canonical_changes_answerable", 6),
                       ("noncanonical_changes_ie", 3), ("noncanonical_changes_answerable", 2),
                       ("changed_instances", 24)):
    chk(f"strict B {_key} {_printed}", _printed, _changes[_key], 0)
chk("strict B changed IE instances 16", 16, _changes["deltas"]["uar"]["changed_instances"], 0)
chk("strict B changed answerable instances 8", 8, _changes["deltas"]["coverage"]["changed_instances"], 0)

# --- mean gate score S on test instances (pooled over three seeds) -----------
_s_by = {"refused answerable": [], "passed answerable": [], "IE": []}
for _seed in (1, 2, 3):
    for _line in (RES / "predictions" / f"evidence_aware_test_seed{_seed}.jsonl").open(encoding="utf-8"):
        if not _line.strip():
            continue
        _row = json.loads(_line)
        _S = _row["gate"]["S"]
        if _row["label"] == "answerable":
            _s_by["passed answerable" if _row["gate"]["passed"] else "refused answerable"].append(_S)
        else:
            _s_by["IE"].append(_S)
chk("Mean S refused answerable 0.653", 0.653, _st.mean(_s_by["refused answerable"]))
chk("Mean S passed answerable 0.860", 0.860, _st.mean(_s_by["passed answerable"]))
chk("Mean S IE 0.542", 0.542, _st.mean(_s_by["IE"]))
with open(RES / "measurement_revision_v1" / "paired_C_vs_B_strict.csv", encoding="utf-8-sig") as fh:
    _sp = [row for row in _csv.DictReader(fh) if row["definition"] == "strict_rule"]
for _row in _sp:
    if _row["metric"] == "uar_gain_B_minus_C":
        chk(f"strict seed {_row['seed']} gain 0.778", 0.778, float(_row["difference"]), 0.0006)
    else:
        printed = {"1": 0.278, "2": 0.311, "3": 0.311}[_row["seed"]]
        chk(f"strict seed {_row['seed']} coverage loss {printed}", printed, float(_row["difference"]), 0.0006)

print("\n--- Phase 4/5 recomputation ---")
bad = 0
for label, paper, computed, tol in rows:
    ok = abs(paper - computed) <= tol
    bad += not ok
    print(f"  {'PASS' if ok else 'FAIL'}  {label:44s} paper {paper:>9.4f}  computed {computed:>9.4f}")
print(f"\n{len(rows) - bad}/{len(rows)} checks pass; {bad} fail")
raise SystemExit(0 if bad == 0 else 1)
