"""Regenerate the three paper figures from the released result files.

Only layout changes: every plotted value is read from results/ (risk_coverage_curve.json,
reports/error_analysis.json, revised/results/recomputed.json).  Axis labels are shortened and
figures are saved with bbox_inches="tight" so that no label is clipped at the canvas edge.

    python revised/scripts/figures.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "revised" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
RES = ROOT / "results"

plt.rcParams.update({"font.size": 8, "axes.unicode_minus": False, "savefig.dpi": 300,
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
    fig, ax = plt.subplots(figsize=(3.4, 2.75), constrained_layout=True)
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
    ax.legend(fontsize=6, loc="upper left", framealpha=0.92, borderpad=0.4, handlelength=1.5,
              labelspacing=0.3)
    save(fig, "fig_risk.png")


def errors():
    d = json.loads((ROOT / "reports" / "error_analysis.json").read_text(encoding="utf-8"))
    types = ["retrieval_failure", "wrong_abstention", "faithfulness_error", "citation_error",
             "hallucinated_answer", "evidence_misjudgment"]
    labels = ["Retrieval\nfailure", "Wrong\nabstention", "Faith-\nfulness", "Citation\nerror",
              "Halluci-\nnation", "Misjudg-\nment"]
    fig, ax = plt.subplots(figsize=(3.6, 2.6), constrained_layout=True)
    xs = np.arange(len(types))
    width = 0.26
    for i, (system, name) in enumerate((("baseline", "A: baseline"), ("prompted", "B: prompted"),
                                       ("evidence_aware", "C: gate"))):
        s = d["systems"][system]
        # Pooled counts over the three seeds, exactly as the text quotes them (269 answered IE
        # questions, 228 hallucinations, ...).  A per-run height would be one third of each bar.
        pooled = {t: v for t, v in s["counts_total"].items()}
        ax.bar(xs + (i - 1) * width, [pooled.get(t, 0) for t in types], width, label=name,
               color=COLORS[system])
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=6)
    ax.set_ylabel("error count (3 seeds pooled)")
    top = max([v for s in d["systems"]
               for v in d["systems"][s]["counts_total"].values()] + [1])
    ax.set_ylim(0, top * 1.22)
    ax.legend(fontsize=7, framealpha=0.92)
    ax.grid(alpha=0.3, axis="y")
    save(fig, "fig_errors.png")


def cost():
    d = json.loads((ROOT / "revised" / "results" / "recomputed.json").read_text(encoding="utf-8"))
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
