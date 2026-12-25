"""Check the printed cells of Tables I--IV against the released result files.

Table I's citation column is checked by ``src/check_table1.py`` against the metric
definition of Section IV-D, because its denominator is a definition, not a stored
aggregate.  Everything else in the four tables is checked here: the number in
``paper/paper_en_ieee.tex`` is parsed from its row and compared with the value
recomputed from ``results/``, cell by cell.  Nothing is read from the LaTeX for the
expected side, so a typo in a table cannot hide.

    python src/check_tables.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
REV = RES / "measurement_revision_v1"
DEFAULT_TEX = ROOT / "paper" / "evidence-aware-persian-rag" / "evidence-aware-persian-rag-revised.tex"

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--tex", type=Path, default=DEFAULT_TEX,
                    help="LaTeX manuscript to check (default: revised release-bundle manuscript)")
args = parser.parse_args()
TEX = args.tex if args.tex.is_absolute() else ROOT / args.tex
if not TEX.exists():
    raise SystemExit(f"FAIL  manuscript not found: {TEX}")

rec = json.loads((RES / "recomputed.json").read_text(encoding="utf-8"))
gate = json.loads((RES / "gate_ablation.json").read_text(encoding="utf-8"))
AG = rec["aggregate"]
SYS = {"A": "baseline", "B": "prompted", "C": "evidence_aware"}
LABEL = {"A": "A: Baseline RAG", "B": "B: Prompted RAG", "C": "C: Evidence-aware RAG"}

with (REV / "taxonomy_counts.csv").open(encoding="utf-8-sig") as fh:
    TAX = {(r["system"], r["error_type"]): r["after_numeric_and_span_gold"]
           for r in csv.DictReader(fh)}

tex = TEX.read_text(encoding="utf-8")
tex_sha256 = hashlib.sha256(TEX.read_bytes()).hexdigest()

results: list[tuple[bool, str]] = []


def chk(name: str, printed: float | None, computed: float, tol: float) -> None:
    if printed is None:
        results.append((False, f"{name}: cell not found in the tex"))
        return
    ok = abs(printed - computed) <= tol
    results.append((ok, f"{name:52s} printed {printed:>9.3f}  computed {computed:>9.3f}"))


def mean(system: str, metric: str) -> float:
    v = AG[system][metric]
    return v["mean"] if isinstance(v, dict) else float(v)


def sd(system: str, metric: str) -> float:
    v = AG[system][metric]
    return v["std"] if isinstance(v, dict) else 0.0


def table_body(label: str) -> str:
    m = re.search(r"\\label\{" + re.escape(label) + r"\}(.*?)\\end\{table\*?\}", tex, re.S)
    if m is None:
        raise SystemExit(f"FAIL  table {label} not found in {TEX}")
    return m.group(1)


def rows(label: str) -> list[list[str]]:
    """Data rows of a table body, as lists of trimmed cells, in print order."""
    out = []
    for line in table_body(label).splitlines():
        line = line.strip()
        if "&" not in line or "\\toprule" in line or "\\midrule" in line or "\\bottomrule" in line:
            continue
        if line.startswith("System") or line.startswith("Score") or line.startswith("\\multicolumn") or line.startswith("&"):
            continue
        cells = [c.strip() for c in line.rstrip("\\ ").split("&")]
        out.append(cells)
    return out


def pm(cell: str) -> tuple[float | None, float | None, float | None]:
    """'65.7$\\pm$1.7' -> (65.7, 1.7, None); '0.95$\\pm$0.10' likewise; 'n/a$^{\\dagger}$' -> (None, None, None)."""
    m = re.match(r"^([0-9.]+)\$\\pm\$([0-9.]+)(?:\s*\((\d+)\))?$", cell)
    if not m:
        return None, None, None
    return float(m.group(1)), float(m.group(2)), (float(m.group(3)) if m.group(3) else None)


def num(cell: str) -> float | None:
    m = re.match(r"^([0-9.]+)$", cell)
    return float(m.group(1)) if m else None


def cellnum(cell: str) -> tuple[float | None, float | None, float | None]:
    """A cell is printed either as '95.9$\\pm$4.2' or, when there is nothing to vary, as '68.9'."""
    v, s, n = pm(cell)
    return (v, s, n) if v is not None else (num(cell), None, None)


# ---------------------------------------------------------------- Table I ----
t1 = {r[0]: r for r in rows("tab:main")}
for letter, system in SYS.items():
    r = t1.get(LABEL[letter])
    if r is None:
        results.append((False, f"Table I row missing: {LABEL[letter]}"))
        continue
    uar, uar_sd, _ = cellnum(r[1])
    chk(f"I {letter} UAR", uar, 100 * mean(system, "uar"), 0.05)
    if uar_sd is not None:
        chk(f"I {letter} UAR sd", uar_sd, 100 * sd(system, "uar"), 0.05)
    ar, ar_sd, _ = cellnum(r[2])
    chk(f"I {letter} abstention recall", ar, 100 * mean(system, "abstention_recall"), 0.05)
    if ar_sd is not None:
        chk(f"I {letter} abstention recall sd", ar_sd, 100 * sd(system, "abstention_recall"), 0.05)
    cov, cov_sd, _ = cellnum(r[3])
    chk(f"I {letter} coverage", cov, 100 * mean(system, "coverage"), 0.05)
    if cov_sd is not None:
        chk(f"I {letter} coverage sd", cov_sd, 100 * sd(system, "coverage"), 0.05)
    acc, acc_sd, n = cellnum(r[4])
    chk(f"I {letter} answer accuracy", acc, 100 * mean(system, "answer_accuracy"), 0.05)
    if acc_sd is not None:
        chk(f"I {letter} answer accuracy sd", acc_sd, 100 * sd(system, "answer_accuracy"), 0.05)
    if n is not None:
        chk(f"I {letter} judged answers (n)", n, mean(system, "n_answer_accuracy"), 0.5)
    lat, lat_sd, _ = cellnum(r[6])
    chk(f"I {letter} latency", lat, mean(system, "latency_mean"), 0.006)
    if lat_sd is not None:
        chk(f"I {letter} latency sd", lat_sd, sd(system, "latency_mean"), 0.006)
    vram, vram_sd, _ = pm(r[7].replace("n/a$^{\\dagger}$", "n/a"))
    if system != "evidence_aware":
        chk(f"I {letter} peak VRAM", vram, sum(rec["vram_per_seed"][system]) / len(rec["vram_per_seed"][system]), 1.0)
        if vram_sd is not None:
            import statistics
            chk(f"I {letter} peak VRAM sd", vram_sd, statistics.stdev(rec["vram_per_seed"][system]), 1.0)
    else:
        results.append(("n/a" in r[7], "I C peak VRAM printed as n/a (full stack not measured)"))

# Table I footnote: 234 accepted answers, RSS 234--248 MiB
accepted = rec["counts"]["evidence_aware"]["answered_total"]
results.append((abs(accepted - 234) < 0.5,
                f"I footnote  C's 234 accepted answers  computed {accepted:.0f}"))
rss = []
for meta in sorted((RES / "predictions").glob("*_test_seed[123].meta.json")):
    if meta.name.startswith("judge_"):
        continue
    rss.extend(float(v) for k, v in json.loads(meta.read_text(encoding="utf-8"))["memory"].items()
               if k == "peak_rss_mb")
rss = rss or [rec["memory"][s]["peak_rss_mb"] for s in ("baseline", "prompted")]
results.append((abs(min(rss) - 234) <= 0.5 and abs(max(rss) - 248) <= 0.5,
                f"I footnote  RSS 234--248 MiB  computed {min(rss):.1f}--{max(rss):.1f}"))

# Footnote claims A's 269/270 IE answers inside the body text, checked in V-B below.
uar_a_values = AG["baseline"]["n_answered_ie"]["values"]
results.append((sum(uar_a_values) == 269, f"V-B  A answers 269 of 270 IE  computed {sum(uar_a_values):.0f}/270"))

# --------------------------------------------------------------- Table II ----
variant_order = ["a_relevance_only", "b_term_coverage_only", "c_coverage_only",
                 "d_coverage_consistency", "e_full_with_conflict"]
t2 = rows("tab:ablation")
frozen = gate["frozen_config_test"]
for row, variant in zip(t2, variant_order):
    v = gate["variants"][variant]["test"]
    tau, _, _ = pm(row[1]) if "\\pm" in row[1] else (num(row[1]), None, None)
    chk(f"II {variant[:22]:22s} tau", tau, v["tau"], 0.001)
    chk(f"II {variant[:22]:22s} UAR", num(row[2]), v["uar"], 0.0006)
    chk(f"II {variant[:22]:22s} coverage", num(row[3]), v["coverage"], 0.0006)
    chk(f"II {variant[:22]:22s} balanced acc.", num(row[4]), v["balanced_accuracy"], 0.0006)
exec_row = t2[len(variant_order)]
chk("II executed tau* frozen  tau", num(exec_row[1]), frozen["tau"], 0.0006)
chk("II executed tau* frozen  UAR", num(exec_row[2]), frozen["uar"], 0.0006)
chk("II executed tau* frozen  coverage", num(exec_row[3]), frozen["coverage"], 0.0006)
chk("II executed tau* frozen  balanced acc.", num(exec_row[4]), frozen["balanced_accuracy"], 0.0006)

# -------------------------------------------------------------- Table III ----
mc: dict[tuple[str, float], tuple[float, float]] = {}
with (RES / "ablation" / "matched_coverage.csv").open(encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        mc[(r["variant"], float(r["target_coverage"]))] = (float(r["uar"]), float(r["coverage"]))
targets = [0.600, 0.650, 0.689, 0.700, 0.800]
header = next(line for line in table_body("tab:matched").splitlines()
              if line.strip().startswith("Score &"))
head_cells = [num(c.strip()) for c in header.strip().rstrip("\\ ").split("&")[1:]]
assert all(h is not None for h in head_cells), head_cells
t3 = rows("tab:matched")
assert len(t3) == 3, f"expected three Table III rows, parsed {len(t3)}"
for row, variant in zip(t3, ["a_relevance_only", "c_coverage_only", "d_coverage_consistency"]):
    for col, head, target in zip(row[1:], head_cells, targets):
        uar, achieved = mc.get((variant, target), (None, None))
        if uar is None:
            results.append((False, f"III {variant} @ {target}: no matched_coverage row"))
            continue
        chk(f"III {variant[:18]:18s} @{target:.3f} UAR", num(col), uar, 0.0006)
        results.append((abs(round(achieved, 3) - head) <= 0.0006,
                        f"III header {head:.3f}  achieved coverage for target {target:.3f}: {achieved:.4f}"))

# --------------------------------------------------------------- Table IV ----
t4 = {r[0]: r for r in rows("tab:cost")}
lat_row = next((r for k, r in t4.items() if k.startswith("Mean latency")), None)
vram_row = next((r for k, r in t4.items() if k.startswith("VRAM above")), None)
replay_row = next((r for k, r in t4.items() if k.startswith("Gate replay")), None)
for i, (letter, system) in enumerate(SYS.items(), start=1):
    lat, lat_sd, _ = pm(lat_row[i])
    chk(f"cost {letter} mean latency", lat, mean(system, "latency_mean"), 0.006)
    if lat_sd is not None:
        chk(f"cost {letter} mean latency sd", lat_sd, sd(system, "latency_mean"), 0.006)
for i, system in enumerate(["baseline", "prompted"], start=1):
    vram, vram_sd, _ = pm(vram_row[i])
    chk(f"cost {chr(64 + i)} VRAM above baseline", vram,
        sum(rec["vram_per_seed"][system]) / len(rec["vram_per_seed"][system]), 1.0)
with (REV / "gate_timing_before_after.csv").open(encoding="utf-8-sig") as fh:
    replays = [float(r["before_replay_total_s"]) for r in csv.DictReader(fh)]
chk("cost C gate replay s/180 q", num(replay_row[3]), max(replays), 0.0006)
results.append((vram_row[3] == "not measured" and "hist." in vram_row[0],
                "cost table C historical VRAM is not measured; separate live row is scoped"))
live = json.loads((RES / "live_e2e_2026-12-11_v1" / "summary.json").read_text(encoding="utf-8"))
live_lat = t4.get("Live-stage sum (s/query)") or t4.get("Live C latency (s/query)")
live_gpu = t4.get("Live system GPU delta (MiB)")
chk("cost live C end-to-end latency (s/query)", num(live_lat[3]) if live_lat else None,
    live["generation"]["per_query_total_s"]["mean"], 0.0005)
chk("cost live C sampled system GPU delta (MiB)", num(live_gpu[3]) if live_gpu else None,
    live["memory"]["gpu_delta_mb"], 0)

# ------------------------------------------------- Table IV: error taxonomy ----
ERR_ORDER = ["retrieval_failure", "wrong_abstention", "evidence_misjudgment",
             "citation_error", "hallucinated_answer", "faithfulness_error"]
t_err = rows("tab:errors")
assert len(t_err) == 3, f"expected three taxonomy rows, parsed {len(t_err)}"
for row, system in zip(t_err, SYS.values()):
    for cell, etype in zip(row[1:], ERR_ORDER):
        chk(f"taxonomy {system[:9]:9s} {etype[:12]:12s}", num(cell),
            float(TAX[(system, etype)]), 0.5)

caption_errors = re.search(r"\\caption\{(Automatic primary-error proxies.*?)\}\s*\\label\{tab:errors\}", tex, re.S)
caption_total = re.search(r"(\d+) item-instances per system", caption_errors.group(1))
caption_remaining = re.search(r"(\d+), (\d+) and (\d+) instances have no flagged primary error", caption_errors.group(1))
with (REV / "taxonomy_per_item.csv").open(encoding="utf-8-sig", newline="") as fh:
    per_item = list(csv.DictReader(fh))
for row, system, remaining in zip(t_err, SYS.values(), caption_remaining.groups()):
    no_flag = float(TAX[(system, "no_primary_error")])
    chk(f"IV {system} caption unflagged", float(remaining), no_flag, 0)
    total = sum(r["system"] == system for r in per_item)
    results.append((sum(float(cell) for cell in row[1:]) + no_flag == total == int(caption_total.group(1)),
                    f"IV {system} row + no_primary_error = {total}; caption = {caption_total.group(1)}"))

# ----------------------------------------------------------------- print ----
bad = 0
print(f"# Every printed table of {TEX.relative_to(ROOT) if TEX.is_relative_to(ROOT) else TEX} against results/")
print(f"# manuscript sha256: {tex_sha256}")
print(f"# (Table I citation column: see src/check_table1.py)")
for ok, line in results:
    bad += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {line}")
print(f"\n{len(results) - bad}/{len(results)} table cells agree with the released results")
raise SystemExit(0 if bad == 0 else 1)
