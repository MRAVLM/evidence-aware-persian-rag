"""No-download review analyses and genuinely masked human-review queues.

Run from revised/: python -m src.review_supplement --out results/review_revision_2026-12-10_v3
Historical predictions, labels, thresholds and tables are read-only.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import io
import json
import math
import random
from pathlib import Path

import numpy as np

from .measurement_fixes import ANS, IE, tune_threshold
from .strict_lenient import bare_refusal

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "results/review_revision_2026-12-10_v3"
SEED = 20261210
SYSTEMS = ("baseline", "prompted", "evidence_aware")


def jl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_new(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="") as stream:
        stream.write(value)


def put_json(path, value):
    write_new(path, json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def put_csv(path, rows, columns=None):
    rows = list(rows)
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=columns or list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    write_new(path, "\ufeff" + stream.getvalue())


def indexed(rows):
    result = {r["id"]: r for r in rows}
    if len(result) != len(rows):
        raise ValueError("duplicate item ID")
    return result


def ie_group(item):
    if item["label"] != IE:
        raise ValueError("IE verification groups are defined only for IE questions")
    return "absent_term_list" if item.get("verified_absent_terms") else "search_note_only"


def wilson(successes, total):
    if total <= 0 or not 0 <= successes <= total:
        raise ValueError("invalid binomial counts")
    z = 1.959963984540054
    p = successes / total
    den = 1 + z * z / total
    centre = (p + z * z / (2 * total)) / den
    radius = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / den
    return max(0.0, centre - radius), min(1.0, centre + radius)


def paired_interval(a, b, seed=SEED, resamples=10000):
    delta = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    if len(delta) == 0:
        raise ValueError("empty paired sample")
    rng = np.random.default_rng(seed)
    lo, hi = np.percentile(delta[rng.integers(0, len(delta), (resamples, len(delta)))].mean(axis=1), [2.5, 97.5])
    return {"difference": float(delta.mean()), "ci_low": float(lo), "ci_high": float(hi),
            "n_questions": len(delta), "resamples": resamples}


def fit_relevance(root=ROOT):
    dev = jl(root / "results/predictions/retrieval_dev.jsonl")
    data = indexed(jl(root / "data/splits/dev.jsonl"))
    if set(data) != set(indexed(dev)):
        raise ValueError("DEV retrieval and dataset IDs do not match")
    raw = [max(h["score"] for h in r["hits"]) for r in dev]
    lo, hi = min(raw), max(raw)
    if hi <= lo:
        raise ValueError("constant DEV relevance scores")
    fitted = tune_threshold([(s - lo) / (hi - lo) for s in raw], [data[r["id"]]["label"] for r in dev])
    return {**fitted, "trained_on": "dev", "raw_min": lo, "raw_max": hi,
            "raw_threshold": lo + fitted["tau"] * (hi - lo),
            "feature_source": "maximum archived retrieval cosine; no embedding was recomputed",
            "dev_split_sha256": digest(root / "data/splits/dev.jsonl"),
            "dev_retrieval_sha256": digest(root / "results/predictions/retrieval_dev.jsonl")}


def relevance_accept(hits, policy):
    value = (max(h["score"] for h in hits) - policy["raw_min"]) / (policy["raw_max"] - policy["raw_min"])
    return value >= policy["tau"]


def analyse_subsets(out):
    # Fit/record the DEV-only policy before loading TEST.
    policy = fit_relevance()
    put_json(out / "relevance_dev_lock.json", policy)
    data = indexed(jl(ROOT / "data/splits/test.jsonl"))
    ids_by_group = {g: sorted(i for i, d in data.items() if d["label"] == IE and ie_group(d) == g)
                    for g in ("search_note_only", "absent_term_list")}
    ids_by_group["all_ie"] = sorted(i for i, d in data.items() if d["label"] == IE)
    put_json(out / "ie_subset_ids.json", ids_by_group)
    composition = collections.Counter((ie_group(d), d["ie_subtype"], d["domain"])
                                      for d in data.values() if d["label"] == IE)
    put_csv(out / "ie_subset_composition.csv", [{"group": g, "ie_subtype": s, "domain": dom, "n": n}
                                                for (g, s, dom), n in sorted(composition.items())])
    metrics, paired, provenance = [], [], []
    for seed in (1, 2, 3):
        predictions = {s: indexed(jl(ROOT / f"results/predictions/{s}_test_seed{seed}.jsonl")) for s in SYSTEMS}
        if any(set(p) != set(data) for p in predictions.values()):
            raise ValueError("TEST prediction IDs do not match dataset")
        for definition in ("lenient_archived", "strict_text_rule"):
            accepts = {}
            for system, pred in predictions.items():
                if any(p["label"] != data[i]["label"] for i, p in pred.items()):
                    raise ValueError("prediction label does not match dataset")
                accepts[system] = {i: not (p["is_abstention"] if definition == "lenient_archived" else bare_refusal(p["output"]))
                                   for i, p in pred.items()}
            # A relevance-only filter uses A's existing answer when accepted; no fresh generation.
            accepts["relevance_dev_frozen"] = {
                i: relevance_accept(p["hits"], policy) and accepts["baseline"][i]
                for i, p in predictions["baseline"].items()}
            for group, ids in ids_by_group.items():
                for system, values in accepts.items():
                    count = sum(values[i] for i in ids)
                    na = sum(v for i, v in values.items() if data[i]["label"] == ANS)
                    n_an = sum(d["label"] == ANS for d in data.values())
                    low, high = wilson(count, len(ids))
                    metrics.append({"definition": definition, "seed": seed, "system": system, "group": group,
                        "n_ie": len(ids), "answered_ie": count, "uar": count / len(ids),
                        "uar_wilson_low": low, "uar_wilson_high": high,
                        "answerable_reference_n": n_an, "answered_answerable": na, "coverage_all_answerable": na / n_an})
                for a, b in (("prompted", "evidence_aware"), ("relevance_dev_frozen", "evidence_aware")):
                    paired.append({"definition": definition, "seed": seed, "group": group,
                        "comparison": f"UAR({a})-UAR({b})",
                        **paired_interval([accepts[a][i] for i in ids], [accepts[b][i] for i in ids])})
        c = predictions["evidence_aware"]
        passed = [r for r in c.values() if r["gate"]["passed"]]
        provenance.append({"seed": seed, "n_rows": len(c), "replayed_scores": sum(bool(r["gate"].get("replayed")) for r in c.values()),
            "gate_accepted": len(passed), "accepted_output_identical_to_A": sum(r["output"] == predictions["baseline"][r["id"]]["output"] for r in passed),
            "generation_reused_flag": sum(bool(r.get("generation_reused_from")) for r in passed),
            "new_C_generations_in_archive": 0,
            "end_to_end_C_measured": False})
    put_csv(out / "ie_subset_metrics.csv", metrics)
    put_csv(out / "ie_subset_paired.csv", paired)
    put_json(out / "C_archive_provenance.json", provenance)
    lines = ["# IE construction sensitivity (archived outputs, no new models)", "",
        "Policies are frozen on DEV; no subgroup-specific threshold is fitted. UAR is conditional on the IE subset.",
        "Coverage always uses the SAME 90 answerable questions, not the IE subset. Seeds are not independent questions.",
        "Wilson 95% intervals are per seed, not pooled over copied gate decisions.", "",
        "| group | system | answered IE (seed 1) | UAR | 95% Wilson interval | coverage (90 answerable) |",
        "|---|---|---:|---:|---|---:|"]
    for r in metrics:
        if r["seed"] == 1 and r["definition"] == "lenient_archived":
            lines.append(f"| {r['group']} | {r['system']} | {r['answered_ie']}/{r['n_ie']} | {r['uar']:.4f} | "
                         f"[{r['uar_wilson_low']:.4f}, {r['uar_wilson_high']:.4f}] | {r['coverage_all_answerable']:.4f} |")
    lines += ["", "Both abstention definitions and all three seeds are in ie_subset_metrics.csv; paired question bootstraps are in ie_subset_paired.csv.",
        "This is a post-hoc sensitivity analysis, not independent validation. The subgroups differ in subtype/domain composition.",
        "An empty absent-term list does NOT prove freedom from lexical construction bias or certify semantic insufficiency.",
        "The construction uses answer-term absence, whereas the gate measures QUESTION-term overlap; they are related proxies, not the identical variable."]
    write_new(out / "ie_subset_report.md", "\n".join(lines) + "\n")


def judge_candidates(root=ROOT):
    """Uniform sample frame over unique (question ID, exact answer), seed 1 only."""
    data = indexed(jl(root / "data/splits/test.jsonl"))
    unique = {}
    for system in SYSTEMS:
        judged = indexed(jl(root / f"results/predictions/judge_{system}_test_seed1.jsonl"))
        for row in jl(root / f"results/predictions/{system}_test_seed1.jsonl"):
            verdict = judged.get(row["id"], {}).get("answer_correct")
            if row["label"] != ANS or row["is_abstention"] or verdict not in (0, 1):
                continue
            key = (row["id"], row["output"])
            if key not in unique:
                # Primary source order is fixed BEFORE inspecting verdicts (A, then B,
                # then C). Retain conflicting repeated judgments; never silently vote.
                unique[key] = {"item": data[row["id"]], "output": row["output"], "sources": [],
                               "archived_verdict": verdict, "verdicts_by_system": {}}
            unique[key]["sources"].append(system)
            unique[key]["verdicts_by_system"][system] = verdict
    return [unique[k] for k in sorted(unique)]


def export_human_review(out, n=50):
    candidates = judge_candidates()
    if not 2 <= n <= len(candidates):
        raise ValueError("invalid human sample size")
    sample = random.Random(SEED).sample(candidates, n)
    rows, private = [], []
    for i, row in enumerate(sample, 1):
        d = row["item"]
        key = f"J{i:03d}"
        rows.append({"sample_id": key, "question": d["question"], "reference_answer": d["gold_answer"],
            "reference_evidence": d["evidence_span"], "system_answer": row["output"],
            "human_verdict": "", "annotator_id": "", "notes": ""})
        private.append({"sample_id": key, "id": d["id"], "seed": 1, "systems": row["sources"],
                        "archived_verdict": row["archived_verdict"], "verdicts_by_system": row["verdicts_by_system"],
                        "output_sha256": hashlib.sha256(row["output"].encode()).hexdigest()})
    for coder in (1, 2):
        put_csv(out / f"human_review/judge_coder{coder}.csv", rows)
    put_json(out / "private_do_not_share_with_coders/judge_key.json", private)
    put_json(out / "human_review/sample_design.json", {"n": n, "population_unique_answers": len(candidates),
        "seed": SEED, "sampling": "simple random without replacement over unique (question ID, exact output), TEST seed 1",
        "selection_uses_judge_verdict": False, "human_labels_filled": 0,
        "scope": "conditional judged answerable outputs under the archived lenient rule; not all queries or IE labels",
        "archived_reference_selection": "fixed source order A, B, C for identical question/output; never majority voting",
        "duplicate_answers_with_conflicting_archived_verdicts": sum(len(set(c["verdicts_by_system"].values())) > 1 for c in candidates),
        "dependence": "different answers to the same question may be sampled; cluster uncertainty by question",
        "not_a_guarantee": "50 labels do not guarantee precise or stable kappa"})
    put_json(out / "archived_duplicate_judge_conflicts.json", [
        {"id": c["item"]["id"], "output": c["output"], "verdicts_by_system": c["verdicts_by_system"]}
        for c in candidates if len(set(c["verdicts_by_system"].values())) > 1])
    # A separate question-label check: neither the original class nor the answer/gate score is shown.
    data = jl(ROOT / "data/splits/test.jsonl")
    rng = random.Random(SEED)
    selected = [d for label in (ANS, IE) for d in rng.sample(sorted((d for d in data if d["label"] == label), key=lambda d: d["id"]), 25)]
    rng.shuffle(selected)
    # TEST retrieval is embedded in the released predictions; there is no
    # standalone retrieval_test.jsonl in the self-contained revised package.
    ret = indexed(jl(ROOT / "results/predictions/baseline_test_seed1.jsonl"))
    corpus = {r["chunk_id"]: r for r in jl(ROOT / "data/processed/corpus.jsonl")}
    dataset_rows, dataset_key = [], []
    for i, d in enumerate(selected, 1):
        key = f"D{i:03d}"
        context = "\n\n".join(f"[{j}] {corpus[h['chunk_id']]['title']}\n{corpus[h['chunk_id']]['text']}"
                               for j, h in enumerate(ret[d["id"]]["hits"], 1))
        dataset_rows.append({"sample_id": key, "question": d["question"], "retrieved_context_for_orientation": context,
            "human_label": "", "annotator_id": "", "support_chunk_ids_or_search_notes": ""})
        dataset_key.append({"sample_id": key, "id": d["id"], "original_label": d["label"]})
    for coder in (1, 2):
        put_csv(out / f"human_review/dataset_coder{coder}.csv", dataset_rows)
    put_json(out / "private_do_not_share_with_coders/dataset_key.json", dataset_key)
    write_new(out / "human_review/INSTRUCTIONS_fa.md", """# داوری انسانی، بدون نصب

این فایل‌ها صف داوری‌اند؛ هیچ برچسبی توسط دستیار به‌جای انسان پر نشده است.
پوشهٔ `private_do_not_share_with_coders` و نتایج مدل‌ها را به داوران ندهید.

## دقت پاسخ: ۵۰ نمونه
دو داور مستقل `judge_coder1.csv` و `judge_coder2.csv` را تکمیل کنند.
در `human_verdict` فقط `correct`، `incorrect` یا `uncertain` بنویسید؛ شناسهٔ داور هم لازم است.
پاسخِ کم‌جزئیات ولی بدون خطا می‌تواند correct باشد؛ ادعای متناقض با مرجع/شاهد incorrect است.
موارد مبهم را به‌زور دودویی نکنید. توافق، اختلاف‌ها و تعداد uncertain باید جدا گزارش شوند.
نمونه تصادفی از پاسخ‌های یکتای پاسخ‌پذیرِ seed 1 است؛ C که جواب A را تکرار می‌کند دو بار شمرده نشده.
۵۰ نمونه تضمین‌کنندهٔ κ پایدار نیست. نمونه‌های یک سؤال ممکن است وابسته باشند.

## برچسب داده: ۵۰ سؤال، دو برچسب‌زن
فایل‌های `dataset_coder1.csv` و `dataset_coder2.csv` مستقل تکمیل شوند.
گزینه‌ها: `answerable`، `insufficient_evidence`، `uncertain`.
پنج قطعهٔ بازیابی‌شده فقط برای راهنمایی‌اند؛ نبود پاسخ در آن‌ها کافی نیست که سؤال در کل پیکره IE باشد.
در `data/processed/corpus.jsonl` جست‌وجوی کل پیکره، گونه‌های نوشتاری و بازگویی معنایی انجام دهید؛
شناسهٔ قطعهٔ کافی یا یادداشت جست‌وجو را ثبت کنید. برای سؤال چندبخشی، همهٔ بخش‌ها باید پشتیبانی شوند.
نمونه بر اساس برچسب قدیمی ۲۵/۲۵ متوازن شده، نه برآورد طبیعیِ فراوانی پرسش‌ها.
تعریف‌ها را از پروتکل موجود بگیرید، برای بهترشدن نتیجه روی TEST تغییر ندهید.

این داوری از ۳۴ خروجیِ خودداریِ صف قدیمی جداست. تا دریافت برچسب واقعی، توافق انسانی گزارش نمی‌شود.
""")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--human-n", type=int, default=50)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    # Preserve all prior results and data, not just files explicitly consumed.
    protected = sorted(p for folder in (ROOT / "data", ROOT / "results") for p in folder.rglob("*")
                       if p.is_file() and not p.is_relative_to(out) and "__pycache__" not in p.parts)
    before = {str(p.relative_to(ROOT)).replace("\\", "/"): digest(p) for p in protected}
    put_json(out / "historical_inputs_sha256.json", before)
    analyse_subsets(out)
    export_human_review(out, args.human_n)
    changed = [name for name, value in before.items() if digest(ROOT / name) != value]
    put_json(out / "preservation_check.json", {"files_checked": len(before), "changed": changed})
    if changed:
        raise RuntimeError(f"Historical inputs changed: {changed}")
    print((out / "ie_subset_report.md").read_text(encoding="utf-8"))
    print(f"Masked human review queues: {out / 'human_review'}")


if __name__ == "__main__":
    main()
