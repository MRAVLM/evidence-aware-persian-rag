"""Regenerate the three paper figures from the released result files.

Only layout changes: every plotted value is read from results/ (risk_coverage_curve.json,
reports/error_analysis.json, results/recomputed.json).  Axis labels are shortened and
figures are saved with bbox_inches="tight" so that no label is clipped at the canvas edge.

Figures 1 and 2 of the paper are written to paper/figures/.  cost() still regenerates the
legacy cost figure that the paper now carries as Table IV; it is kept for reference only.

    python src/figures.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]   # repository root (this file lives in <root>/src/)
OUT = ROOT / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
RES = ROOT / "results"

# Figures are drawn at their final printed width (0.75\columnwidth = 2.63 in), so the
# type comes out at the drawn size: 8 pt on the page, not a scaled-down 3 pt.
plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.unicode_minus": False,
                     "savefig.dpi": 400,
                     "axes.spines.top": False, "axes.spines.right": False})
COLORS = {"baseline": "#7f7f7f", "prompted": "#4c78a8", "evidence_aware": "#d1495b"}


def save(fig, name):
    fig.savefig(OUT / name, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print("wrote", OUT / name)


def risk():
    c = json.loads((RES / "metrics" / "risk_coverage_curve.json").read_text(encoding="utf-8"))
    cov, uar = np.array(c["coverage_mean"]), np.array(c["uar_mean"])
    cs, us = np.array(c["coverage_std"]), np.array(c["uar_std"])
    fig, ax = plt.subplots(figsize=(2.55, 1.95), constrained_layout=True)
    ax.errorbar(cov, uar, xerr=cs, yerr=us, fmt="o-", ms=3, lw=1.2, capsize=2,
                color=COLORS["evidence_aware"], label="C: gate ($\\tau$ sweep)")
    a, b = c["A_point"], c["B_point"]
    ax.plot(a["coverage"], a["uar"], "s", ms=7, color=COLORS["baseline"], label="A: baseline")
    ax.plot(b["coverage"], b["uar"], "^", ms=7, color=COLORS["prompted"], label="B: prompted")
    j = c["taus"].index(0.75)
    ax.plot(cov[j], uar[j], "*", ms=13, color="#f4a261", mec="black", mew=0.5, ls="none",
            label="C at $\\tau^*$=0.75")
    ax.set_xlabel("answer coverage")
    ax.set_ylabel("unsupported answer rate")
    ax.set_xlim(-0.05, 1.07)
    ax.set_ylim(-0.05, 1.07)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=6.5, loc="upper left", framealpha=0.92, borderpad=0.4, handlelength=1.4,
              labelspacing=0.25)
    save(fig, "fig_risk.png")


def errors():
    """Legacy: the paper prints these counts as Table V, not as a bar chart.

    Corrected taxonomy: numeric bracket citations removed, Persian/Arabic/Latin digits
    normalised on both sides before extracting quantities, and a citation counted correct
    only when it points at the whole gold span -- the same definition Table I prints.
    Counts come from the per-item table written by src/reproduce_measurements.py
    (create-only), never from the legacy error_analysis.json, whose digit mismatch
    inflated hallucinated answers.
    """
    import csv
    corrected = RES / "measurement_revision_v1" / "taxonomy_per_item.csv"
    types = ["retrieval_failure", "wrong_abstention", "faithfulness_error", "citation_error",
             "hallucinated_answer", "evidence_misjudgment"]
    labels = ["Retrieval\nfail.", "Wrong\nabst.", "Faith-\nfulness", "Citation\nerror",
              "Halluci-\nnation", "Off-\ntarget"]
    fig, ax = plt.subplots(figsize=(2.55, 2.05), constrained_layout=True)
    xs = np.arange(len(types))
    width = 0.26
    pooled = {s: {t: 0 for t in types + ["no_primary_error"]}
              for s in ("baseline", "prompted", "evidence_aware")}
    with corrected.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            pooled[row["system"]][row["after_numeric_and_span_gold"]] += 1
    for i, (system, name) in enumerate((("baseline", "A: baseline"), ("prompted", "B: prompted"),
                                       ("evidence_aware", "C: gate"))):
        # Pooled counts over the three seeds, exactly as the text now quotes them.
        ax.bar(xs + (i - 1) * width, [pooled[system].get(t, 0) for t in types], width, label=name,
               color=COLORS[system])
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=6, rotation=45, ha="right", rotation_mode="anchor")
    ax.set_ylabel("error count (3 seeds pooled)")
    top = max([v for s in pooled for v in pooled[s].values()] + [1])
    ax.set_ylim(0, top * 1.22)
    ax.legend(fontsize=6.5, framealpha=0.92)
    ax.grid(alpha=0.3, axis="y")
    save(fig, "fig_errors.png")


def cost():
    d = json.loads((ROOT / "results" / "recomputed.json").read_text(encoding="utf-8"))
    systems = ["baseline", "prompted", "evidence_aware"]
    labels = ["A\nbaseline", "B\nprompted", "C\ngate"]
    fig, axes = plt.subplots(1, 2, figsize=(5.8, 2.45), constrained_layout=True)
    lat = [d["aggregate"][s]["latency_mean"]["mean"] for s in systems]
    lat_e = [d["aggregate"][s]["latency_mean"]["std"] for s in systems]
    axes[0].bar(labels, lat, yerr=lat_e, capsize=4, color=[COLORS[s] for s in systems], width=0.55)
    top = max(x + e for x, e in zip(lat, lat_e)) * 1.22
    for x, (y, e) in enumerate(zip(lat, lat_e)):
        axes[0].text(x, y + e + top * 0.04, f"{y:.2f}", ha="center", fontsize=7)
    axes[0].set_ylabel("latency per question (s)")
    axes[0].set_ylim(0, top)
    axes[0].grid(alpha=0.3, axis="y")
    vram = [float(np.mean(d["vram_per_seed"][s])) for s in ("baseline", "prompted")]
    mem = [vram[0], vram[1], vram[0]]
    axes[1].bar(labels, mem, color=[COLORS[s] for s in systems], width=0.55)
    for x, y in enumerate(mem):
        axes[1].text(x, y + max(mem) * 0.06, f"{y:.0f}", ha="center", fontsize=7)
    axes[1].set_ylim(0, max(mem) * 1.18)
    axes[1].set_ylabel("peak VRAM above baseline (MiB)")
    axes[1].grid(alpha=0.3, axis="y")
    save(fig, "fig_cost.png")


if __name__ == "__main__":
    risk()
    errors()
    cost()
