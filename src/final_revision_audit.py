"""Read-only arithmetic for the final manuscript audit; no labels or model calls.

    python -m src.final_revision_audit B1
    python -m src.final_revision_audit B2
    python -m src.final_revision_audit B3
    python -m src.final_revision_audit context
    python -m src.final_revision_audit taxonomy
"""
from __future__ import annotations

import argparse
import csv
import json
import statistics
from collections import Counter
from pathlib import Path

from . import measurement_fixes as f
from .strict_lenient import CANONICAL, bare_refusal
from .text_utils import normalize

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
REV = RES / "measurement_revision_v1"


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def json_rows(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def curve_summary():
    path = REV / "uar_coverage_operating_curve.csv"
    rows = [r for r in csv_rows(path) if float(r["tau"]) == 0.10]
    assert sorted(int(r["seed"]) for r in rows) == [1, 2, 3]
    scores = {r["id"]: r["gate"]["S"] for r in json_rows(
        RES / "predictions" / "evidence_aware_test_seed1.jsonl")}
    per_seed = []
    for r in rows:
        ni, na = int(r["n_ie"]), int(r["n_answerable"])
        ai, aa = int(r["answered_ie"]), int(r["answered_answerable"])
        assert abs(ai / ni - float(r["uar"])) < 1e-12
        assert abs(aa / na - float(r["coverage"])) < 1e-12
        raw = json_rows(RES / "predictions" / f"baseline_test_seed{r['seed']}.jsonl")
        replay = [{**p, "is_abstention": p["is_abstention"] or scores[p["id"]] < 0.10} for p in raw]
        assert f.decision_metrics(replay)["answered_ie"] == ai
        assert f.decision_metrics(replay)["answered_answerable"] == aa
        per_seed.append({"seed": int(r["seed"]), "answered_ie": ai, "n_ie": ni,
                         "refused_ie": ni - ai, "answered_answerable": aa,
                         "n_answerable": na, "coverage": aa / na, "uar": ai / ni,
                         "gate_blocked_ie": sum(p["label"] == f.IE and scores[p["id"]] < 0.10 for p in raw),
                         "inherited_A_refusals_above_threshold": [p["id"] for p in raw
                             if p["label"] == f.IE and p["is_abstention"] and scores[p["id"]] >= 0.10]})
    return {"source": str(path.relative_to(ROOT)), "tau": 0.10, "per_seed": per_seed,
            "answered_ie_pooled": sum(r["answered_ie"] for r in per_seed),
            "n_ie_pooled": sum(r["n_ie"] for r in per_seed),
            "mean_uar": statistics.mean(r["uar"] for r in per_seed),
            "mean_coverage": statistics.mean(r["coverage"] for r in per_seed)}


def strict_summary():
    path = REV / "strict_lenient_estimates.csv"
    rows = {r["definition"]: r for r in csv_rows(path) if r["system"] == "B"}
    changes = []
    canonical_plus_content = 0
    for seed in (1, 2, 3):
        for r in json_rows(RES / "predictions" / f"prompted_test_seed{seed}.jsonl"):
            canonical = normalize(CANONICAL) in normalize(r["output"])
            strict = bare_refusal(r["output"])
            canonical_plus_content += canonical and not strict
            if bool(r["is_abstention"]) != strict:
                assert r["is_abstention"] and not strict
                changes.append({"seed": seed, "id": r["id"], "label": r["label"],
                                "canonical": canonical, "detector": r["abstention_detector"]})
    counts = Counter((r["label"], r["canonical"]) for r in changes)
    deltas = {}
    for metric, label in (("uar", f.IE), ("coverage", f.ANS)):
        old = float(rows["lenient_detector"][metric])
        new = float(rows["strict_rule"][metric])
        count = sum(r["label"] == label for r in changes)
        n = sum(sum(r["label"] == label for r in json_rows(
            RES / "predictions" / f"prompted_test_seed{s}.jsonl")) for s in (1, 2, 3))
        assert abs((new - old) * n - count) < 1e-10
        deltas[metric] = {"lenient": old, "strict": new, "denominator": n,
                          "changed_instances": count}
    return {"source": str(path.relative_to(ROOT)),
            "prediction_sources": "results/predictions/prompted_test_seed{1,2,3}.jsonl",
            "count_rule": "normalized canonical substring present AND NOT bare_refusal(output)",
            "canonical_plus_content": canonical_plus_content, "deltas": deltas,
            "canonical_changes_ie": counts[(f.IE, True)],
            "canonical_changes_answerable": counts[(f.ANS, True)],
            "noncanonical_changes_ie": counts[(f.IE, False)],
            "noncanonical_changes_answerable": counts[(f.ANS, False)],
            "changed_instances": len(changes),
            "changed_detector_counts": dict(Counter(r["detector"] for r in changes)),
            "changes": changes}


def citation_summary():
    path = REV / "citations_micro_macro.csv"
    csv_values = {(r["system"], int(r["seed"])): r for r in csv_rows(path)
                  if r["split"] == "test" and r["gold_definition"] == "span_gold"}
    chunks = json_rows(ROOT / "data" / "processed" / "corpus.jsonl")
    by_title = {}
    for chunk in chunks:
        by_title.setdefault(chunk["title"], []).append(chunk)
    items = json_rows(ROOT / "data" / "splits" / "test.jsonl")
    gold = {r["id"]: f.gold_chunks(r, [c for title in r.get("gold_evidence", [])
                                     for c in by_title.get(title, [])], "span_gold")
            for r in items}
    systems = {}
    for system in ("prompted", "evidence_aware"):
        per_seed = []
        for seed in (1, 2, 3):
            rows = json_rows(RES / "predictions" / f"{system}_test_seed{seed}.jsonl")
            computed = f.citation_metrics(rows, gold)
            stored = csv_values[(system, seed)]
            for key in ("correct_citations", "total_citations", "micro"):
                assert abs(computed[key] - float(stored[key])) < 1e-12, (system, seed, key)
            per_seed.append({"seed": seed, **computed})
        systems[system] = {"per_seed": per_seed,
                           "mean_micro": statistics.mean(r["micro"] for r in per_seed),
                           "sd_micro": statistics.stdev(r["micro"] for r in per_seed),
                           "pooled_micro": sum(r["correct_citations"] for r in per_seed)
                           / sum(r["total_citations"] for r in per_seed)}
    accepted, exact = 0, 0
    for seed in (1, 2, 3):
        a = {r["id"]: r for r in json_rows(RES / "predictions" / f"baseline_test_seed{seed}.jsonl")}
        for c in json_rows(RES / "predictions" / f"evidence_aware_test_seed{seed}.jsonl"):
            if not c["is_abstention"]:
                accepted += 1
                exact += c["output"].encode("utf-8") == a[c["id"]]["output"].encode("utf-8")
    return {"source": str(path.relative_to(ROOT)), "raw_citation_counts_agree": True,
            "systems": systems, "accepted_C_outputs": accepted, "C_equal_A_bytes": exact}


def context_summary():
    archive = ROOT.parent / "results" / "_archive_cpu_llamacpp" / "predictions"
    path = archive / "prompted_test_seed1.jsonl"
    cpu = json_rows(path)
    gpu = json_rows(RES / "predictions" / "prompted_test_seed1.jsonl")
    meta = json.loads((archive / "prompted_test_seed1.meta.json").read_text(encoding="utf-8"))
    gpu_meta = json.loads((RES / "predictions" / "prompted_test_seed1.meta.json").read_text(encoding="utf-8"))
    cpu_second = json_rows(archive / "prompted_test_seed2.jsonl")
    first = {r["id"]: r for r in cpu}
    second = {r["id"]: r for r in cpu_second}
    common = first.keys() & second.keys()
    changed = sum(first[i]["is_abstention"] != second[i]["is_abstention"] for i in common)
    gpu_uar = statistics.mean(f.decision_metrics(json_rows(
        RES / "predictions" / f"prompted_test_seed{s}.jsonl"))["uar"] for s in (1, 2, 3))
    annotation = []
    for split in ("dev", "test"):
        p = REV / "annotation" / f"{split}_B_canonical_plus_extra.csv"
        rows = csv_rows(p)
        filled = [r for r in rows if r["human_label"].strip()]
        annotation.append({"source": str(p.relative_to(ROOT)), "rows": len(rows),
                           "model_suggested_label_nonempty": sum(bool(r["model_suggested_label"].strip()) for r in rows),
                           "preexisting_human_label_nonempty": len(filled),
                           "filled_values_equal_suggestions": sum(r["human_label"] == r["model_suggested_label"] for r in filled)})
    return {"cpu_source": str(path), "split": meta["split"], "seed": meta["seed"],
            "n": len(cpu), "metrics": f.decision_metrics(cpu),
            "ordered_ids_equal_GPU_test": [r["id"] for r in cpu] == [r["id"] for r in gpu],
            "questions_labels_equal_GPU_test": [(r["id"], r["question"], r["label"]) for r in cpu]
            == [(r["id"], r["question"], r["label"]) for r in gpu],
            "cpu_template_hash": meta["template_hash"], "gpu_template_hash": gpu_meta["template_hash"],
            "cpu_second_seed_n": len(cpu_second), "cpu_seed_pair_common": len(common),
            "cpu_seed_pair_changed": changed, "cpu_seed_pair_changed_fraction": changed / len(common),
            "GPU_mean_minus_CPU_seed1_UAR_percentage_points": 100 * (gpu_uar - f.decision_metrics(cpu)["uar"]),
            "annotation_cells_not_modified_or_authenticated": annotation}


def taxonomy_summary():
    path = REV / "taxonomy_per_item.csv"
    counts = Counter((r["system"], r["after_numeric_and_span_gold"]) for r in csv_rows(path))
    result = {}
    for system in ("baseline", "prompted", "evidence_aware"):
        sub = {flag: n for (s, flag), n in counts.items() if s == system}
        result[system] = {"counts": sub, "flagged": sum(n for k, n in sub.items() if k != "no_primary_error"),
                          "no_primary_error": sub["no_primary_error"], "total": sum(sub.values())}
    return {"source": str(path.relative_to(ROOT)), "systems": result}


SECTIONS = {"B1": curve_summary, "B2": strict_summary, "B3": citation_summary,
            "context": context_summary, "taxonomy": taxonomy_summary}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("section", choices=tuple(SECTIONS) + ("all",), default="all", nargs="?")
    args = parser.parse_args()
    result = ({k: fun() for k, fun in SECTIONS.items()} if args.section == "all"
              else SECTIONS[args.section]())
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
