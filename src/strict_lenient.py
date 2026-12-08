"""Strict vs lenient abstention decisions from the released predictions and labels.

Three decision definitions, no fitting:

* ``lenient_detector`` -- the historical deterministic rule shipped with the
  predictions (``is_abstention`` in each prediction file). Unchanged.
* ``strict_rule`` -- an abstention only if the output is the canonical refusal and
  nothing besides punctuation and bracket citations. Mechanical, needs no label.
* ``strict_labels`` -- an abstention only where a reviewer wrote ``pure_abstain``;
  ``hybrid_answer`` and ``answer_only`` count as answers. Rows without a label keep
  the detector's decision, and the coverage of that substitution is reported so a
  partial label set can never look complete.

``pure_abstain`` / ``hybrid_answer`` / ``answer_only`` come from
``annotation/*_B_canonical_plus_extra.csv``. The script never invents a label: it reads
the ``human_label`` column first and falls back to ``model_suggested_label`` only when
asked to, and the output says which source was used.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import re
import statistics

from . import measurement_fixes as f
from .text_utils import normalize

REV = __import__("pathlib").Path(__file__).resolve().parents[1]
RESULTS = REV / "results"
OUT = RESULTS / "measurement_revision_v1"
ANN = OUT / "annotation"
SYSTEMS = {"baseline": "A", "prompted": "B", "evidence_aware": "C"}
CANONICAL = "شواهد موجود برای پاسخ قطعی کافی نیست"
LABELS = ("pure_abstain", "hybrid_answer", "answer_only")
ABSTAINING = {"pure_abstain", "hybrid_answer"}


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def write_csv(path, rows, columns=None):
    columns = columns or list(rows[0])
    with open(path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in columns})


def load_labels(source):
    """(split, seed, id) -> label, and the per-source counts actually used."""
    labels, sources = {}, collections.Counter()
    for split in ("dev", "test"):
        path = ANN / f"{split}_B_canonical_plus_extra.csv"
        for row in read_csv(path):
            label = row.get("human_label", "").strip()
            origin = "human"
            if not label and source == "suggested":
                label, origin = row.get("model_suggested_label", "").strip(), "model_suggested"
            if label:
                if label not in LABELS:
                    raise SystemExit(f"unknown label {label!r} for {row['id']}")
                labels[(split, int(row["seed"]), row["id"])] = label
                sources[origin] += 1
    return labels, sources


LETTER = re.compile(r"[A-Za-z\u0600-\u06FF]")


# normalize() drops punctuation, so a template label arrives as a bare leading word.
LEAD = re.compile(r"^\s*(?:پاسخ|جواب)\s*")


def bare_refusal(output):
    """True if the canonical sentence is all there is, up to a ``پاسخ:`` label,
    punctuation and bracket citations."""
    norm = LEAD.sub("", normalize(output))
    canon = normalize(CANONICAL)
    if canon not in norm:
        return False
    rest = f.strip_citations(norm.replace(canon, " ", 1))
    return not LETTER.search(rest)


def decisions(system, split, seed, labels, definition):
    path = RESULTS / "predictions" / f"{system}_{split}_seed{seed}.jsonl"
    rows = [json.loads(line) for line in path.open(encoding="utf-8") if line.strip()]
    out = []
    for row in rows:
        abstained = bool(row["is_abstention"])
        if definition == "strict_rule":
            abstained = bare_refusal(row["output"])
        elif definition == "strict_labels":
            label = labels.get((split, seed, row["id"]))
            if label is not None:
                abstained = label == "pure_abstain"
        out.append({**row, "is_abstention": abstained})
    return out


def summarise(rows):
    m = f.decision_metrics(rows)
    return {k: m[k] for k in ("n_answerable", "n_ie", "answered_answerable", "answered_ie",
                              "uar", "abstention_recall", "coverage", "wrong_abstention")}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--labels", choices=("human", "suggested"), default="suggested",
                        help="which column to trust when human_label is empty")
    args = parser.parse_args()
    labels, sources = load_labels(args.labels)

    per_seed, pooled = [], collections.defaultdict(list)
    for definition in ("lenient_detector", "strict_rule", "strict_labels"):
        for split in ("dev", "test"):
            seeds = (1,) if split == "dev" else (1, 2, 3)
            for system in SYSTEMS:
                for seed in seeds:
                    try:
                        rows = decisions(system, split, seed, labels, definition)
                    except FileNotFoundError:
                        continue
                    summary = summarise(rows)
                    per_seed.append({"split": split, "system": system, "letter": SYSTEMS[system],
                                     "seed": seed, "definition": definition, **summary})
                    if split == "test":
                        pooled[(system, definition)].append(summary)

    table = []
    for system, letter in SYSTEMS.items():
        for definition in ("lenient_detector", "strict_rule", "strict_labels"):
            runs = pooled[(system, definition)]
            if not runs: continue
            def mean_sd(key):
                values = [r[key] for r in runs]
                return statistics.mean(values), (statistics.stdev(values) if len(values) > 1 else 0.0)
            uar, uar_sd = mean_sd("uar")
            cov, cov_sd = mean_sd("coverage")
            rec, rec_sd = mean_sd("abstention_recall")
            table.append({"system": letter, "definition": definition,
                          "uar": uar, "uar_sd": uar_sd, "abstention_recall": rec,
                          "abstention_recall_sd": rec_sd, "coverage": cov, "coverage_sd": cov_sd,
                          "answered_ie_mean": statistics.mean([r["answered_ie"] for r in runs]),
                          "answered_answerable_mean": statistics.mean([r["answered_answerable"] for r in runs]),
                          "seeds": len(runs)})

    write_csv(OUT / "strict_lenient_by_seed.csv", per_seed)
    write_csv(OUT / "strict_lenient_estimates.csv", table)

    # Paired C-vs-B differences under each definition, questions as the unit.
    import numpy as np
    rng = np.random.default_rng(20261208)
    paired = []
    for definition in ("lenient_detector", "strict_rule"):
        for seed in (1, 2, 3):
            b_rows = decisions("prompted", "test", seed, labels, definition)
            c_rows = decisions("evidence_aware", "test", seed, labels, definition)
            c_by_id = {r["id"]: r for r in c_rows}
            for label, name in ((f.IE, "uar_gain_B_minus_C"), (f.ANS, "coverage_loss_B_minus_C")):
                diffs = np.array([int(not r["is_abstention"]) - int(not c_by_id[r["id"]]["is_abstention"])
                                  for r in b_rows if r["label"] == label])
                means = diffs[rng.integers(0, len(diffs), (10000, len(diffs)))].mean(axis=1)
                lo, hi = np.percentile(means, [2.5, 97.5])
                paired.append({"definition": definition, "seed": seed, "metric": name,
                               "difference": round(float(diffs.mean()), 4),
                               "ci_low": round(float(lo), 4), "ci_high": round(float(hi), 4),
                               "n_questions": len(diffs), "resamples": 10000})
    write_csv(OUT / "paired_C_vs_B_strict.csv", paired)
    provenance = {"labels_used": args.labels, "n_labels": sum(sources.values()),
                  "label_sources": dict(sources), "bootstrap_resamples": 10000, "rng_seed": 20261208,
                  "strict_rule": "the canonical refusal must be the whole output apart from a پاسخ: label, punctuation and bracket citations",
                  "lenient_detector": "the historical shipped rule: a refusal match anywhere counts"}
    (OUT / "strict_lenient_provenance.json").write_text(
        json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    used = sum(sources.values())
    lines = [f"# Strict vs lenient, test split, {used} labels read "
             f"({sources['human']} human, {sources['model_suggested']} model-suggested)", "",
             "| system | definition | UAR % | abst. recall % | coverage % | answered IE (of 90) | answered answerable (of 90) |",
             "|---|---|---|---|---|---|---|"]
    for row in table:
        lines.append(f"| {row['system']} | {row['definition']} | {100*row['uar']:.1f} ± {100*row['uar_sd']:.1f} | "
                     f"{100*row['abstention_recall']:.1f} ± {100*row['abstention_recall_sd']:.1f} | "
                     f"{100*row['coverage']:.1f} ± {100*row['coverage_sd']:.1f} | "
                     f"{row['answered_ie_mean']:.0f} | {row['answered_answerable_mean']:.0f} |")
    (OUT / "strict_lenient_estimates.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nlabels read: {used} ({sources['human']} human, {sources['model_suggested']} model-suggested)")


if __name__ == "__main__":
    main()
