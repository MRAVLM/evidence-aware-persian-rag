"""Versioned measurement repair; historical artifacts are read-only.

Run from the project root:
  python -m revised.src.reproduce_measurements snapshot
  python -m revised.src.reproduce_measurements run
  python -m revised.src.reproduce_measurements show

No article/README/PDF changes. Strict decisions require human labels and a
development-only policy lock; no policy is inferred from the test set.
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import hashlib
import io
import json
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np
import yaml

from . import measurement_fixes as f
from .label_suggestions import SUGGESTED
from .text_utils import normalize, term_coverage

REV = Path(__file__).resolve().parents[1]
PROJECT = REV.parent
DEFAULT_OUT = REV / "results" / "measurement_revision_v1"
SYSTEMS = ("baseline", "prompted", "evidence_aware")
SEEDS = (1, 2, 3)
TARGETS = (0.60, 0.65, 0.689, 0.70, 0.80)
BOOT = 10000
RNG_SEED = 0
ERRORS = ("retrieval_failure", "wrong_abstention", "faithfulness_error", "citation_error",
          "hallucinated_answer", "evidence_misjudgment", "needs_judge_input", "no_primary_error")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def jl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def js(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def put(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Never replace previous measurements, annotations, or policy locks.
    with path.open("x", encoding="utf-8", newline="") as stream:
        stream.write(text)


def put_json(path, value):
    put(path, json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def put_csv(path, rows, columns=None):
    rows = list(rows)
    columns = columns or (list(rows[0]) if rows else [])
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)
    put(path, "\ufeff" + stream.getvalue())


def rel(path):
    try:
        return str(Path(path).relative_to(PROJECT)).replace("\\", "/")
    except ValueError:
        return str(path)


def protected_files(out):
    folders = [PROJECT / "results", PROJECT / "data", PROJECT / "paper",
               REV / "results", REV / "data", REV / "paper"]
    files = set()
    for folder in folders:
        if folder.exists():
            files.update(p for p in folder.rglob("*") if p.is_file()
                         and not p.is_relative_to(out) and "__pycache__" not in p.parts)
    files.update(p for p in [PROJECT / "README.md", REV / "README.md"] if p.exists())
    return sorted(files)


def snapshot(out):
    if out.exists():
        raise FileExistsError(f"Output already exists; choose a new --out: {out}")
    hashes = {rel(p): sha(p) for p in protected_files(out)}
    put_json(out / "preservation_manifest.json", {"created_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                                                 "sha256": hashes})
    print(json.dumps({"command": "snapshot", "protected_files": len(hashes),
                      "manifest": rel(out / "preservation_manifest.json")}, ensure_ascii=False))


def preservation(out, save=False):
    before = js(out / "preservation_manifest.json")["sha256"]
    changes = [{"path": path, "before": digest, "after": sha(PROJECT / path) if (PROJECT / path).exists() else None}
               for path, digest in before.items() if not (PROJECT / path).exists() or sha(PROJECT / path) != digest]
    result = {"checked_files": len(before), "changed_files": len(changes), "changes": changes}
    if save:
        put_json(out / "preservation_check.json", result)
    if changes:
        raise RuntimeError(json.dumps(result, ensure_ascii=False))
    print(json.dumps({"preservation_check": result}, ensure_ascii=False))
    return result


def prediction_path(system, split, seed, judge=False):
    name = f"{'judge_' if judge else ''}{system}_{split}_seed{seed}.jsonl"
    for folder in [REV / "results/predictions", PROJECT / "results/predictions"]:
        if (folder / name).exists():
            return folder / name
    return None


def inventory(out):
    rows, loaded, inputs = [], {}, {}
    for split in ("dev", "test"):
        for system in SYSTEMS:
            for seed in SEEDS:
                path = prediction_path(system, split, seed)
                values = jl(path) if path else []
                if path:
                    loaded[(split, system, seed)] = values
                    inputs[rel(path)] = sha(path)
                meta = js(path.with_suffix(".meta.json")) if path and path.with_suffix(".meta.json").exists() else {}
                rows.append({"split": split, "system": system, "seed": seed,
                             "status": "present" if path else "نیازمند ورودی کاربر: فایل پیش‌بینی موجود نیست",
                             "n_rows": len(values), "path": rel(path) if path else "",
                             "backend": meta.get("model", {}).get("backend", ""),
                             "quantization": meta.get("model", {}).get("quantization", "")})
    put_csv(out / "input_inventory.csv", rows)
    put_json(out / "prediction_inputs_sha256.json", inputs)
    return rows, loaded


def export_annotations(out, loaded, canonical):
    counts = []
    columns = ["key", "split", "system", "id", "seed", "label", "question", "output",
               "output_sha256", "source_file", "candidate_canonical_plus_extra", "legacy_is_abstention",
               "human_label", "annotator_id", "notes", "policy_sha256",
               "model_suggested_label", "observed_shape"]
    for split in ("dev", "test"):
        candidate_rows, review_rows = [], []
        for (sp, system, seed), values in loaded.items():
            if sp != split:
                continue
            for row in values:
                candidate = f.canonical_candidate(row["output"], canonical)
                canonical_present = normalize(canonical) in normalize(row["output"])
                suggested = (SUGGESTED.get((split, row["id"], seed), "")
                             if system == "prompted" and candidate else "")
                item = dict(zip(columns, [f"{split}:{system}:{seed}:{row['id']}", split, system, row["id"], seed,
                    row["label"], row["question"], row["output"], f.text_hash(row["output"]),
                    rel(prediction_path(system, split, seed)), candidate, row["is_abstention"], "", "", "", "",
                    suggested, f.observed_shape(row["output"], canonical) if suggested else ""]))
                if system == "prompted" and candidate:
                    candidate_rows.append(item)
                # R2: even canonical-only/generated fixed refusals are NOT auto-labelled pure.
                if candidate or canonical_present or row["is_abstention"]:
                    review_rows.append(item)
        put_csv(out / "annotation" / f"{split}_B_canonical_plus_extra.csv", candidate_rows, columns)
        put_csv(out / "annotation" / f"{split}_all_systems_review.csv", review_rows, columns)
        counts.append({"split": split, "B_candidates": len(candidate_rows), "all_systems_review": len(review_rows)})
    put_json(out / "annotation/status.json", {
        "status": "نیازمند ورودی کاربر",
        "allowed_human_labels": sorted(f.HUMAN_LABELS),
        "instructions": ["Only a human fills human_label/annotator_id; the agent supplies no suggested verdict.",
                         "First label DEV and submit a written policy based on DEV only.",
                         "Lock that policy before annotating/applying it to TEST.",
                         "The TEST export is a labelling queue, not evidence for policy design.",
                         "Extra text can be the permitted explanation of missing information; candidate does not mean hybrid.",
                         "Supplemental queues include legacy refusals/canonical-only cases, since R2 forbids auto pure labels."]})
    return counts


def score_features(split):
    """Use archived component scores for ablation, not for any timing claim."""
    if split == "dev":
        return jl(REV / "results/predictions/gate_scores_dev_seed1.jsonl")
    return [{"id": r["id"], "label": r["label"], **r["gate"]}
            for r in jl(REV / "results/predictions/evidence_aware_test_seed1.jsonl")]


def fit_dev(out, corpus, datasets):
    dev = score_features("dev")
    x = np.array([[r["coverage_c"], r["consistency_c"], r["conflict_c"]] for r in dev])
    labels = [r["label"] for r in dev]
    selected = {kind: f.fit_weighted_gate(x, labels, kind)
                for kind in ("d_coverage_consistency", "e_full_with_conflict")}
    retrieval = {r["id"]: r for r in jl(REV / "results/predictions/retrieval_dev.jsonl")}
    terms, relevance = [], []
    for r in dev:
        hits = retrieval[r["id"]]["hits"]
        relevance.append(max(h["score"] for h in hits))
        evidence = " ".join(corpus[h["chunk_id"]]["text"] for h in hits)
        terms.append(term_coverage(datasets["dev"][r["id"]]["question"], evidence)[0])
    bounds = {"r": [min(relevance), max(relevance)], "t": [min(terms), max(terms)]}
    # Written before opening TEST features for ablation evaluation.
    lock = {"trained_on": "dev", "dev_features_sha256": sha(REV / "results/predictions/gate_scores_dev_seed1.jsonl"),
            "dev_split_sha256": sha(REV / "data/splits/dev.jsonl"), "selected": selected,
            "r_t_bounds_dev": bounds, "tie_break": "first maximum BA, weights ascending then tau ascending",
            "feature_source": "archived calibrated components; not newly computed embeddings",
            "bootstrap_targets_predeclared": TARGETS, "bootstrap_resamples": BOOT, "rng_seed": RNG_SEED}
    put_json(out / "ablation_dev_lock.json", lock)
    return lock


def ablation(out, lock, datasets, corpus):
    old = js(REV / "results/gate_ablation.json")
    test = score_features("test")
    matrix = np.array([[r["coverage_c"], r["consistency_c"], r["conflict_c"]] for r in test])
    labels = np.array([r["label"] for r in test])
    rows, scores = [], {}
    for kind, fitted in lock["selected"].items():
        w = fitted["weights"]
        v = matrix @ np.array([w[0], w[1], -w[2]])
        scores[kind] = v
        accept = v >= fitted["tau"]
        before = old["variants"][kind]
        rows.append({"variant": kind, "weight_candidates": fitted["n_weight_candidates"],
            "w1": w[0], "w2": w[1], "w3": w[2], "tau_dev": fitted["tau"],
            "dev_balanced_accuracy": fitted["dev_balanced_accuracy"],
            "before_uar": before["test"]["uar"], "after_uar": float(np.mean(accept[labels == f.IE])),
            "before_coverage": before["test"]["coverage"], "after_coverage": float(np.mean(accept[labels == f.ANS]))})
    put_csv(out / "ablation_before_after.csv", rows)
    r_values, t_values = [], []
    for p in jl(REV / "results/predictions/evidence_aware_test_seed1.jsonl"):
        r_values.append(max(h["score"] for h in p["hits"]))
        t_values.append(term_coverage(p["question"], " ".join(corpus[h["chunk_id"]]["text"] for h in p["hits"]))[0])
    r_lo, r_hi = lock["r_t_bounds_dev"]["r"]
    t_lo, t_hi = lock["r_t_bounds_dev"]["t"]
    scores = {"relevance_only": (np.array(r_values) - r_lo) / (r_hi - r_lo),
              "coverage_only": ((0.5 * np.array(r_values) + 0.5 * np.array(t_values)) - 0.5 * (r_lo + t_lo))
                               / (0.5 * (r_hi + t_hi - r_lo - t_lo)), **scores,
              "frozen_gate": np.array([r["S"] for r in test])}
    names = list(scores)
    an = np.array([scores[n][labels == f.ANS] for n in names])
    ie = np.array([scores[n][labels == f.IE] for n in names])
    rng = np.random.default_rng(RNG_SEED)
    idx_an = rng.integers(0, an.shape[1], (BOOT, an.shape[1]))
    idx_ie = rng.integers(0, ie.shape[1], (BOOT, ie.shape[1]))
    results, paired = [], []
    old_boot = js(REV / "results/ablation/matched_bootstrap.json")
    for target in TARGETS:
        values = f.matched_bootstrap(an, ie, target, idx_an, idx_ie)
        for name, v in zip(names, values):
            for estimand, key in (("rethresholded_matched_coverage", "rethreshold"), ("conditional_fixed_threshold", "fixed")):
                lo, hi = np.percentile(v[f"{key}_uar"], [2.5, 97.5])
                clo, chi = np.percentile(v[f"{key}_coverage"], [2.5, 97.5])
                results.append({"variant": name, "target": target, "estimand": estimand, "tau_point": v["tau"],
                    "achieved_coverage": v["point_coverage"], "uar": v["point_uar"], "uar_ci_low": lo,
                    "uar_ci_high": hi, "coverage_ci_low": clo, "coverage_ci_high": chi, "resamples": BOOT})
                if name != "relevance_only":
                    difference = values[0][f"{key}_uar"] - v[f"{key}_uar"]
                    dlo, dhi = np.percentile(difference, [2.5, 97.5])
                    historical = old_boot.get(f"{target:.3f}", {}) if name == "frozen_gate" else {}
                    paired.append({"comparison": f"UAR(relevance_only)-UAR({name})", "target": target,
                        "estimand": estimand, "difference": values[0]["point_uar"] - v["point_uar"],
                        "ci_low": dlo, "ci_high": dhi, "before_ci_low": historical.get("ci95", [None, None])[0],
                        "before_ci_high": historical.get("ci95", [None, None])[1], "resamples": BOOT})
    put_csv(out / "matched_coverage_bootstrap.csv", results)
    put_csv(out / "matched_coverage_paired.csv", paired)
    put_json(out / "bootstrap_estimands.json", {
        "sampling_unit": "question; paired across scores; independently resampled within answerable and IE strata",
        "rethresholded_matched_coverage": "FPR of each fixed dev-fitted score at its empirical answerable-score quantile; quantile is re-estimated in each resample",
        "conditional_fixed_threshold": "FPR conditional on thresholds chosen once at the original TEST answerable quantile; thresholds held fixed in resamples",
        "ties": "accept all scores >= threshold; achieved coverage and its interval reported; never break ties using IE outcomes",
        "scope": "diagnostic gate-acceptance estimands, not deployed test-tuned thresholds and not strict abstention metrics",
        "weights": "fixed at development-only fit; no weight refit in test resamples", "resamples": BOOT,
        "confidence_interval": "percentile 2.5,97.5", "rng_seed": RNG_SEED})


def core_tables(out, loaded, corpus, datasets):
    doc_chunks = collections.defaultdict(list)
    for chunk in corpus.values():
        chunk["normalized_text"] = normalize(chunk["text"])
        doc_chunks[chunk["title"]].append(chunk)
    gold = {}
    for split in datasets:
        for definition in ("span_gold", "lexical_proxy"):
            gold[(split, definition)] = {i: f.gold_chunks(d, [c for title in d.get("gold_evidence", []) for c in doc_chunks[title]], definition)
                                         for i, d in datasets[split].items() if d["label"] == f.ANS}
    retrieval, citations, decisions, tax_per_item = [], [], [], []
    for (split, system, seed), rows in loaded.items():
        metrics = f.decision_metrics(rows)
        decisions.append({"split": split, "system": system, "seed": seed, "definition": "lenient",
                          "status": "historical decisions retained", **metrics})
        decisions.append({"split": split, "system": system, "seed": seed, "definition": "strict",
                          "status": "نیازمند ورودی کاربر", **{key: None for key in metrics}})
        for definition in ("lexical_proxy", "span_gold"):
            retrieval.append({"split": split, "system": system, "seed": seed, "gold_definition": definition,
                              **f.retrieval_metrics(rows, gold[(split, definition)])})
            citations.append({"split": split, "system": system, "seed": seed, "abstention_definition": "lenient",
                              "gold_definition": definition, **f.citation_metrics(rows, gold[(split, definition)])})
        if split != "test":
            continue
        judge = {j["id"]: j for j in jl(prediction_path(system, split, seed, judge=True))}
        for row in rows:
            ev = " ".join(corpus[h["chunk_id"]]["text"] for h in row["hits"])
            legacy_gold = set(row.get("gold_chunk_ids", []))
            strict_gold = gold[(split, "span_gold")].get(row["id"], set())
            old = f.taxonomy_type(row, judge.get(row["id"], {}), ev, legacy_gold, False)
            numeric = f.taxonomy_type(row, judge.get(row["id"], {}), ev, legacy_gold, True)
            final = f.taxonomy_type(row, judge.get(row["id"], {}), ev, strict_gold, True)
            tax_per_item.append({"system": system, "seed": seed, "id": row["id"], "before": old,
                                 "after_numeric_only": numeric, "after_numeric_and_span_gold": final,
                                 "changed_numeric_only": old != numeric, "changed_combined": old != final})
    put_csv(out / "decisions_strict_lenient.csv", decisions)
    put_csv(out / "retrieval_by_definition.csv", retrieval)
    put_csv(out / "citations_micro_macro.csv", citations)
    put_csv(out / "taxonomy_per_item.csv", tax_per_item)
    counts, changes = [], []
    for system in SYSTEMS:
        sub = [r for r in tax_per_item if r["system"] == system]
        for error in ERRORS:
            counts.append({"system": system, "error_type": error,
                           **{name: sum(r[key] == error for r in sub) for name, key in
                              [("before", "before"), ("after_numeric_only", "after_numeric_only"),
                               ("after_numeric_and_span_gold", "after_numeric_and_span_gold")]},
                           "decision_definition": "lenient; strict pending human input"})
        changes.append({"system": system, "changed_numeric_only": sum(r["changed_numeric_only"] for r in sub),
                        "changed_combined": sum(r["changed_combined"] for r in sub)})
    put_csv(out / "taxonomy_counts.csv", counts)
    put_csv(out / "taxonomy_changed_counts.csv", changes)
    return gold


def decision_comparisons(out, loaded):
    variance, paired = [], []
    for split in ("dev", "test"):
        for system in SYSTEMS:
            for a, b in ((1, 2), (1, 3), (2, 3)):
                one, two = loaded.get((split, system, a)), loaded.get((split, system, b))
                if one is None or two is None:
                    continue
                left, right = {r["id"]: r for r in one}, {r["id"]: r for r in two}
                ids = sorted(left.keys() & right.keys())
                variance.append({"split": split, "system": system, "definition": "lenient", "seed_a": a, "seed_b": b,
                                 "n_common": len(ids), "changed_decisions": sum(left[i]["is_abstention"] != right[i]["is_abstention"] for i in ids)})
        for seed in SEEDS:
            b, c = loaded.get((split, "prompted", seed)), loaded.get((split, "evidence_aware", seed))
            if b is None or c is None:
                continue
            right = {r["id"]: r for r in c}
            for label, metric in ((f.IE, "uar_gain_B_minus_C"), (f.ANS, "coverage_loss_B_minus_C")):
                diffs = np.array([int(not r["is_abstention"]) - int(not right[r["id"]]["is_abstention"])
                                  for r in b if r["label"] == label])
                rng = np.random.default_rng(RNG_SEED)
                means = diffs[rng.integers(0, len(diffs), (BOOT, len(diffs)))].mean(axis=1)
                lo, hi = np.percentile(means, [2.5, 97.5])
                paired.append({"split": split, "seed": seed, "definition": "lenient", "metric": metric,
                               "difference": float(diffs.mean()), "ci_low": lo, "ci_high": hi,
                               "n_questions": len(diffs), "resamples": BOOT})
    put_csv(out / "seed_decision_changes.csv", variance)
    put_csv(out / "paired_C_vs_B.csv", paired)


def costs_and_curve(out, loaded, config):
    timing, curve, latency = [], [], []
    scores = {r["id"]: r["gate"]["S"] for r in loaded[("test", "evidence_aware", 1)]}
    vector_files = sorted(p for p in PROJECT.rglob("*") if p.is_file() and p.suffix.lower() in
                          {".npy", ".npz", ".safetensors", ".pt", ".pth", ".bin", ".faiss"}
                          and ".git" not in p.parts and not p.is_relative_to(out))
    put_json(out / "vector_inventory.json", {"searched_root": str(PROJECT), "files": [rel(p) for p in vector_files],
        "required": ["chunk embedding matrix and chunk ID order", "query embedding matrix and question ID order"],
        "status": "نیازمند ورودی کاربر: بردار ذخیره‌شده پیدا نشد" if not vector_files else "explicit matrices/ID mapping required"})
    for seed in SEEDS:
        rows = loaded[("test", "evidence_aware", seed)]
        meta = js(prediction_path("evidence_aware", "test", seed).with_suffix(".meta.json"))
        timing.append({"seed": seed, "before_replay_total_s": meta["gate_time_seconds_total"],
                       "after_actual_feature_median_s_per_query": None, "after_actual_feature_p95_s_per_query": None,
                       "requested_queries": len(rows), "requested_repetitions": 100,
                       "status": "نیازمند ورودی کاربر: ماتریس بردار و نگاشت شناسه‌ها"})
        latency.append({"seed": seed, "before_reported_mean_s": float(np.mean([r["latency_seconds"] for r in rows])),
                        "after_composite_estimate_s": float(np.mean([r["latency_seconds"] for r in rows])),
                        "measurement_type": "composite_estimate_from_archived_retrieval_A_generation_and_replay",
                        "full_C_executed": False, "actual_feature_overhead_available": False})
        base = loaded[("test", "baseline", seed)]
        for tau in config["gate"]["tau_grid"]:
            changed = [{**r, "is_abstention": r["is_abstention"] or scores[r["id"]] < tau} for r in base]
            curve.append({"name": "UAR–coverage operating curve", "seed": seed, "tau": tau,
                          "definition": "lenient", **f.decision_metrics(changed)})
    put_csv(out / "gate_timing_before_after.csv", timing)
    put_csv(out / "C_latency_composite.csv", latency)
    put_csv(out / "uar_coverage_operating_curve.csv", curve)


def fmt(v):
    if v is None or v == "":
        return "—"
    if isinstance(v, (float, np.floating)):
        return f"{v:.6f}"
    return str(v)


def markdown_table(columns, rows):
    return "\n".join(["| " + " | ".join(columns) + " |", "|" + "|".join("---" for _ in columns) + "|"]
                     + ["| " + " | ".join(fmt(r.get(k)) for k in columns) + " |" for r in rows])


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def make_summary(out, inventory_rows, annotation_counts):
    lines = ["# جدول‌های جدید؛ پیش از تغییر مقاله", "", "## ورودی انسانی", "",
             markdown_table(["split", "B_candidates", "all_systems_review"], annotation_counts), "",
             "strict: نیازمند ورودی کاربر. هیچ برچسب pure_abstain/hybrid_answer توسط اسکریپت تولید نشده است.", "",
             "## تصمیم‌ها؛ میانگین روی seedهای موجود آزمون، lenient", ""]
    decisions = read_csv(out / "decisions_strict_lenient.csv")
    aggregate = []
    for system in SYSTEMS:
        rows = [r for r in decisions if r["split"] == "test" and r["system"] == system and r["definition"] == "lenient"]
        aggregate.append({"system": system, "before_uar": float(np.mean([float(r["uar"]) for r in rows])),
            "after_lenient_uar": float(np.mean([float(r["uar"]) for r in rows])),
            "before_coverage": float(np.mean([float(r["coverage"]) for r in rows])),
            "after_lenient_coverage": float(np.mean([float(r["coverage"]) for r in rows])), "strict": "نیازمند ورودی کاربر"})
    lines += [markdown_table(list(aggregate[0]), aggregate), "", "## بازیابی؛ آزمون، seed مشترک", ""]
    retrieval = [r for r in read_csv(out / "retrieval_by_definition.csv") if r["split"] == "test" and r["system"] == "baseline" and r["seed"] == "1"]
    lines += [markdown_table(["gold_definition", "n_answerable", "recall_at_1", "recall_at_5", "mrr_at_5"], retrieval),
              "", "## Citation precision؛ میانگین seedها، تصمیم lenient ثابت", ""]
    cited = read_csv(out / "citations_micro_macro.csv")
    citation_summary = []
    for system in SYSTEMS:
        item = {"system": system}
        for definition, name in [("lexical_proxy", "before_proxy"), ("span_gold", "after_span")]:
            sub = [r for r in cited if r["split"] == "test" and r["system"] == system and r["gold_definition"] == definition]
            for metric in ("micro", "macro"):
                item[f"{name}_{metric}"] = float(np.mean([float(r[metric]) for r in sub if r[metric]]))
        citation_summary.append(item)
    lines += [markdown_table(list(citation_summary[0]), citation_summary), "", "## Taxonomy؛ شمارش نهایی و سپس شمار موارد جابه‌جا‌شده", ""]
    taxonomy = [r for r in read_csv(out / "taxonomy_counts.csv") if r["error_type"] != "no_primary_error"]
    lines += [markdown_table(["system", "error_type", "after_numeric_only", "after_numeric_and_span_gold"], taxonomy), "",
              markdown_table(["system", "changed_numeric_only", "changed_combined"], read_csv(out / "taxonomy_changed_counts.csv")), "",
              "این شمارش‌ها تصمیم‌های lenient فعلی را ثابت نگه می‌دارند؛ شمارش strict تا ورودی انسانی متوقف است.", "",
              "## Ablation؛ پارامترها فقط روی dev انتخاب شده‌اند", "",
              markdown_table(["variant", "weight_candidates", "w1", "w2", "w3", "tau_dev", "before_uar", "after_uar", "before_coverage", "after_coverage"], read_csv(out / "ablation_before_after.csv")), "",
              "## Bootstrap؛ relevance منهای frozen gate", ""]
    paired = [r for r in read_csv(out / "matched_coverage_paired.csv") if r["comparison"].endswith("(frozen_gate)") and r["target"] in ("0.689", "0.7")]
    lines += [markdown_table(["target", "estimand", "difference", "ci_low", "ci_high", "before_ci_low", "before_ci_high"], paired), "",
              "## زمان دروازه", "", markdown_table(["seed", "before_replay_total_s", "after_actual_feature_median_s_per_query", "after_actual_feature_p95_s_per_query", "status"], read_csv(out / "gate_timing_before_after.csv")), "",
              "## موارد متوقف", "",
              "- خودداری strict، تغییر تصمیم strict و gain زوجی strict: نیازمند برچسب انسانی dev، قفل سیاست و سپس برچسب انسانی test.",
              "- خروجی‌های dev در seedهای غایب: نیازمند فایل خام؛ اجرا/عدد جایگزین ساخته نشد.",
              "- زمان واقعی دروازه: نیازمند بردارهای query/chunk و نگاشت شناسه‌ها؛ عدد replay جای آن ننشسته است.",
              "- متن مقاله، README و PDF انجام شد (مرحله‌های ۶ و ۷: PDF شش‌صفحه‌ای (هش‌ها در results/measurement_revision_v1/article_revision_log.md)). داوری دوباره با نمونهٔ ماسک‌شده انجام نشد: نسخه، پرامپت و تاریخ داور دوم در آرشیو نیست.", ""]
    put(out / "tables_before_after.md", "\n".join(lines))


def run(out):
    preservation(out)
    put_json(out / "analysis_protocol.json", {"created_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "strict_policy": "not defined; human DEV labels and human-authored policy required",
        "gold_primary": "complete normalized evidence span inside gold-document chunk",
        "gold_secondary": "historical >=50 percent token-overlap lexical proxy, reported separately",
        "taxonomy": "strip numeric bracket citations before extracting output numbers; normalize output and evidence identically; historical grounding and precedence retained",
        "bootstrap_targets": TARGETS, "bootstrap_resamples": BOOT, "rng_seed": RNG_SEED,
        "article_edit_approval": "not received", "python": sys.version, "platform": platform.platform()})
    inventory_rows, loaded = inventory(out)
    config = yaml.safe_load((PROJECT / "config.yaml").read_text(encoding="utf-8"))
    annotation_counts = export_annotations(out, loaded, config["generation"]["abstention_phrase"])
    corpus = {r["chunk_id"]: r for r in jl(REV / "data/processed/corpus.jsonl")}
    datasets = {s: {r["id"]: r for r in jl(REV / f"data/splits/{s}.jsonl")} for s in ("dev", "test")}
    lock = fit_dev(out, corpus, datasets)
    core_tables(out, loaded, corpus, datasets)
    decision_comparisons(out, loaded)
    costs_and_curve(out, loaded, config)
    ablation(out, lock, datasets, corpus)
    make_summary(out, inventory_rows, annotation_counts)
    preservation(out, save=True)
    print(json.dumps({"command": "run", "output": rel(out), "annotation_exports": annotation_counts,
        "missing_prediction_files": [r for r in inventory_rows if r["n_rows"] == 0],
        "strict_status": "نیازمند ورودی کاربر", "gate_benchmark_status": "نیازمند بردار ذخیره‌شده",
        "article_and_pdf": "not changed; waiting for table approval"}, ensure_ascii=False, indent=2))


def benchmark(args):
    """Requires genuine stored matrices. Never synthesize embeddings from old scores."""
    chunk_vectors = np.load(args.chunk_vectors, allow_pickle=False)
    query_vectors = np.load(args.query_vectors, allow_pickle=False)
    chunk_ids, query_ids = js(args.chunk_ids), js(args.query_ids)
    if isinstance(chunk_ids, dict):
        chunk_ids = chunk_ids["chunk_ids"]
    if isinstance(query_ids, dict):
        query_ids = query_ids["query_ids"]
    if chunk_vectors.ndim != 2 or query_vectors.ndim != 2 or chunk_vectors.shape[1] != query_vectors.shape[1]:
        raise ValueError("Embedding dimensions do not match")
    if len(chunk_ids) != len(chunk_vectors) or len(query_ids) != len(query_vectors):
        raise ValueError("ID order must match matrix row count")
    if len(set(chunk_ids)) != len(chunk_ids) or len(set(query_ids)) != len(query_ids):
        raise ValueError("Duplicate embedding IDs")
    for vectors in (chunk_vectors, query_vectors):
        if not np.isfinite(vectors).all() or not np.allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-4):
            raise ValueError("Expected stored normalized finite embeddings; do not silently transform them")
    corpus = {r["chunk_id"]: r for r in jl(REV / "data/processed/corpus.jsonl")}
    rows = jl(prediction_path("baseline", "test", 1))
    ci, qi = {i: k for k, i in enumerate(chunk_ids)}, {i: k for k, i in enumerate(query_ids)}
    config = yaml.safe_load((PROJECT / "config.yaml").read_text(encoding="utf-8"))
    prepared = [(r, [corpus[h["chunk_id"]]["text"] for h in r["hits"]],
                 query_vectors[qi[r["id"]]], chunk_vectors[[ci[h["chunk_id"]] for h in r["hits"]]]) for r in rows]
    # One full warm-up pass excluded from samples. Disk I/O/model encoding excluded.
    for r, texts, qv, cv in prepared:
        f.compute_vector_features(r["question"], texts, qv, cv, config["gate"]["conflict_cues"], config["gate"]["coverage"]["alpha"])
    samples = np.empty((len(rows), 100), dtype=np.int64)
    rng = np.random.default_rng(RNG_SEED)
    for rep in range(100):
        for idx in rng.permutation(len(rows)):
            r, texts, qv, cv = prepared[idx]
            start = time.perf_counter_ns()
            f.compute_vector_features(r["question"], texts, qv, cv, config["gate"]["conflict_cues"], config["gate"]["coverage"]["alpha"])
            samples[idx, rep] = time.perf_counter_ns() - start
    destination = args.out / "actual_gate_benchmark"
    put_csv(destination / "samples.csv", ({"id": row["id"], "repetition": rep + 1, "nanoseconds": int(samples[i, rep])}
             for i, row in enumerate(rows) for rep in range(100)))
    put_csv(destination / "per_question.csv", ({"id": r["id"], "repetitions": 100,
             "median_seconds": float(np.median(samples[i]) / 1e9),
             "p95_seconds": float(np.percentile(samples[i], 95) / 1e9)} for i, r in enumerate(rows)))
    info = {"n_questions": len(rows), "repetitions": 100, "n_timed_calls": int(samples.size),
            "pooled_median_seconds": float(np.median(samples) / 1e9),
            "pooled_p95_seconds": float(np.percentile(samples, 95) / 1e9),
            "feature_computation": "term coverage, query-chunk similarities, chunk consistency, conflict cue feature",
            "excluded": "disk loading, model encoding, warm-up pass, end-to-end generation",
            "inputs_sha256": {str(p): sha(p) for p in (args.chunk_vectors, args.query_vectors, args.chunk_ids, args.query_ids)},
            "platform": platform.platform(), "python": sys.version, "numpy": np.__version__}
    put_json(destination / "summary.json", info)
    print(json.dumps(info, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("snapshot", "run", "show", "preservation", "benchmark"))
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--chunk-vectors", type=Path)
    parser.add_argument("--query-vectors", type=Path)
    parser.add_argument("--chunk-ids", type=Path)
    parser.add_argument("--query-ids", type=Path)
    args = parser.parse_args()
    if args.command == "snapshot":
        snapshot(args.out)
    elif args.command == "run":
        run(args.out)
    elif args.command == "show":
        print((args.out / "tables_before_after.md").read_text(encoding="utf-8"))
    elif args.command == "preservation":
        preservation(args.out)
    else:
        if not all((args.chunk_vectors, args.query_vectors, args.chunk_ids, args.query_ids)):
            parser.error("benchmark needs real --chunk-vectors --query-vectors --chunk-ids --query-ids")
        benchmark(args)


if __name__ == "__main__":
    main()
