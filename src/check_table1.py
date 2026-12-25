"""Check Table I's citation column against the metric definition of Section IV-D.

The definition is a *micro* average over all numeric bracket citations (one outside
the top-$k$ counts wrong), against the gold span.  This script recomputes that number
per seed from ``citations_micro_macro.csv`` and compares it with the cell printed in
``paper/paper_en_ieee.tex``; it also prints the historical "valid references only"
macro so the abandoned denominator stays auditable.

    python src/check_table1.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "measurement_revision_v1"
DEFAULT_TEX = ROOT / "paper" / "evidence-aware-persian-rag" / "evidence-aware-persian-rag-revised.tex"

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--tex", type=Path, default=DEFAULT_TEX,
                    help="LaTeX manuscript to check (default: revised release-bundle manuscript)")
args = parser.parse_args()
TEX = args.tex if args.tex.is_absolute() else ROOT / args.tex
if not TEX.exists():
    raise SystemExit(f"FAIL  manuscript not found: {TEX}")
SYSTEMS = ("baseline", "prompted", "evidence_aware")
LABELS = {"baseline": "A: Baseline RAG", "prompted": "B: Prompted RAG", "evidence_aware": "C: Evidence-aware RAG"}

with (RESULTS / "citations_micro_macro.csv").open(encoding="utf-8-sig") as fh:
    rows = [r for r in csv.DictReader(fh) if r["split"] == "test" and r["gold_definition"] == "span_gold"]
rows_by_system = {s: sorted((r for r in rows if r["system"] == s), key=lambda r: int(r["seed"])) for s in SYSTEMS}

print("# Table I citation precision, span gold, micro over all numeric brackets")
print(f"{'system':22s} {'seed':>4s} {'correct':>7s} {'citations':>9s} {'micro':>6s}")
for system in SYSTEMS:
    for r in rows_by_system[system]:
        print(f"{LABELS[system]:22s} {r['seed']:>4s} {r['correct_citations']:>7s} {r['total_citations']:>9s} "
              f"{float(r['micro']):>6.3f}")

computed = {}
print(f"\n{'system':22s} {'mean':>6s} {'sd':>6s} {'citations/seed':>14s}")
for system in SYSTEMS:
    sub = rows_by_system[system]
    micro = np.array([float(r["micro"]) for r in sub])
    cites = np.array([int(r["total_citations"]) for r in sub], dtype=float)
    computed[system] = {"mean": micro.mean() * 100, "sd": micro.std(ddof=1) * 100, "n": int(round(cites.mean()))}
    c = computed[system]
    print(f"{LABELS[system]:22s} {c['mean']:6.1f} {c['sd']:6.1f} {c['n']:>14d}")

print("\n# Historical column (valid stored refs only), macro over citing answers; not printed")
with (RESULTS / "citation_before_after_pooled.csv").open(encoding="utf-8-sig") as fh:
    for r in csv.DictReader(fh):
        print(f"{LABELS[r['system']]:22s} pooled micro {100 * float(r['historical_valid_refs_only_micro']):5.1f}  "
              f"pooled macro {100 * float(r['historical_valid_refs_only_macro']):5.1f}  "
              f"pooled citations {r['historical_citation_count']}")

tex = TEX.read_text(encoding="utf-8")
print(f"\n# manuscript: {TEX.relative_to(ROOT) if TEX.is_relative_to(ROOT) else TEX}")
print(f"# manuscript sha256: {hashlib.sha256(TEX.read_bytes()).hexdigest()}")
cells = {}
for system in SYSTEMS:
    m = re.search(r"^" + re.escape(LABELS[system]) + r".*?&.*?&.*?&.*?&.*?&\s*([0-9.]+)\$\\pm\$([0-9.]+)(?: \((\d+)\))?", tex, re.M)
    if m:
        cells[system] = {"mean": float(m.group(1)), "sd": float(m.group(2)), "n": m.group(3)}
caption = re.search(r"\\caption\{Main results.*?\}\s*\n\\label\{tab:main\}", tex, re.S)
definition = re.search(r"\\emph\{Citation precision\}.*?invisible to it\.", tex, re.S)

print("\n# tex Table I cells vs the definition")
ok = True
for system in SYSTEMS:
    cell = cells.get(system)
    c = computed[system]
    if cell is None:
        print(f"FAIL  {LABELS[system]}: citation cell not found")
        ok = False
        continue
    for name, printed, expected in (("mean", cell["mean"], c["mean"]), ("sd", cell["sd"], c["sd"])):
        status = "PASS" if abs(printed - expected) <= 0.051 else "FAIL"
        ok &= status == "PASS"
        print(f"{status}  {LABELS[system]:22s} {name:4s} printed {printed:6.1f}  computed {expected:6.1f}")

for name, condition, detail in (
        ("caption names the micro denominator", bool(caption and "micro over all brackets" in caption.group(0)),
         "Table I caption"),
        ("definition is micro over all numeric brackets",
         bool(definition and "micro over all numeric brackets" in definition.group(0)), "Section IV-D"),
        ("definition names the gold span", bool(definition and "gold span" in definition.group(0)), "Section IV-D")):
    print(f"{'PASS' if condition else 'FAIL'}  {name}  ({detail})")
    ok &= condition

print(f"\n{'table and definition agree' if ok else 'table and definition DISAGREE'}")
raise SystemExit(0 if ok else 1)
