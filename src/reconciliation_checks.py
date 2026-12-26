"""Deterministic split, score, bootstrap and manuscript integrity checks.

This script reads only released local files. It performs no model inference.
It targets the revised release-bundle manuscript by default. Pass ``--tex`` to
select another LaTeX source. The unresolved mean-S decision is reported as
AUTHOR_INPUT_REQUIRED; use ``--enforce-author-decisions`` to make it exit 1.

    python -m src.reconciliation_checks
    python -m src.reconciliation_checks --enforce-author-decisions
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TEX = ROOT / "paper" / "evidence-aware-persian-rag" / "evidence-aware-persian-rag-revised.tex"
PRED = ROOT / "results" / "predictions"
LIVE = ROOT / "results" / "live_e2e_2026-12-11_v1"
MANIFEST = ROOT / "results" / "measurement_revision_v1" / "preservation_manifest.json"
DEV_LOCK = ROOT / "results" / "measurement_revision_v1" / "ablation_dev_lock.json"

EXPECTED = {
    "mean_s": {
        "refused_answerable": (28, 0.652746),
        "passed_answerable": (62, 0.860200),
        "insufficient_evidence": (90, 0.541836),
    },
    "residual_uar": {
        "missing_fact": (12, 108, 0.111111),
        "out_of_corpus": (3, 81, 0.037037),
        "partial_coverage": (33, 81, 0.407407),
    },
    "h2": {
        1: (0.100000, 0.033333, 0.166667),
        2: (0.100000, 0.044444, 0.166667),
        3: (0.100000, 0.044444, 0.166667),
    },
    "live": (180, 176, 165, 180),
    "structure": (6, 5, 1, 1, 27),
    "cited_keys": 22,
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def close(left: float, right: float, tol: float = 5e-7) -> bool:
    return abs(left - right) <= tol


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--tex", type=Path, default=DEFAULT_TEX,
                    help="LaTeX manuscript to check (default: revised release-bundle manuscript)")
parser.add_argument("--enforce-author-decisions", action="store_true",
                    help="exit nonzero while the mean-S author-input marker remains")
args = parser.parse_args()
TEX = args.tex if args.tex.is_absolute() else ROOT / args.tex
if not TEX.exists():
    raise SystemExit(f"FAIL  manuscript not found: {TEX}")

checks: list[tuple[bool, str, str]] = []
author_inputs: list[str] = []


def check(ok: bool, label: str, detail: str = "") -> None:
    checks.append((bool(ok), label, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {label}" + (f"  [{detail}]" if detail else ""))


def author_input(label: str, detail: str) -> None:
    author_inputs.append(label)
    print(f"AUTHOR_INPUT_REQUIRED  {label}  [{detail}]")


print(f"Repository root: {ROOT}")
print(f"Manuscript: {TEX.relative_to(ROOT) if TEX.is_relative_to(ROOT) else TEX}")
print(f"Manuscript sha256: {sha256(TEX)}")
print(f"HEAD: {__import__('subprocess').check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()}")

tex = TEX.read_text(encoding="utf-8")
original = (ROOT / "paper/evidence-aware-persian-rag/evidence-aware-persian-rag.tex").read_text(encoding="utf-8")

# --- split counts and hashes -------------------------------------------------
print("\nSPLIT COUNTS AND HASHES")
for split in ("dev", "test"):
    data = jsonl(ROOT / f"data/splits/{split}.jsonl")
    actual = Counter((r["domain"], r["label"]) for r in data)
    summary = json.loads((ROOT / "data/splits/split_summary.json").read_text(encoding="utf-8"))
    for domain in ("education", "it", "org"):
        for label in ("answerable", "insufficient_evidence"):
            key = f"{domain}|{label}"
            count = actual[(domain, label)]
            documented = summary["strata"][key][split]
            check(count == documented, f"{split} {key}", f"jsonl={count} summary={documented}")
    expected_total = 90 if split == "dev" else 180
    check(len(data) == expected_total, f"{split} row count", f"{len(data)}")

manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))["sha256"]
dev_lock = json.loads(DEV_LOCK.read_text(encoding="utf-8"))
dev_hash = sha256(ROOT / "data/splits/dev.jsonl")
test_hash = sha256(ROOT / "data/splits/test.jsonl")
check(dev_hash == manifest["data/splits/dev.jsonl"], "dev hash matches preservation manifest", dev_hash)
check(test_hash == manifest["data/splits/test.jsonl"], "test hash matches preservation manifest", test_hash)
check(dev_hash == dev_lock["dev_split_sha256"], "dev hash matches ablation_dev_lock", dev_hash)
summary_hash = sha256(ROOT / "data/splits/split_summary.json")
historical_summary = manifest["data/splits/split_summary.json"]
print(f"NOTE  split_summary.json historical manifest hash {historical_summary}; "
      f"corrected file hash {summary_hash}")
check(summary_hash != historical_summary, "split_summary.json is the corrected derived file",
      "historical manifest preserves the pre-correction hash")

# --- mean archived S ---------------------------------------------------------
print("\nMEAN ARCHIVED GATE SCORE S (per seed)")
mean_results = {}
for seed in (1, 2, 3):
    data = jsonl(PRED / f"evidence_aware_test_seed{seed}.jsonl")
    groups = {
        "refused_answerable": [r for r in data if r["label"] == "answerable" and not r["gate"]["passed"]],
        "passed_answerable": [r for r in data if r["label"] == "answerable" and r["gate"]["passed"]],
        "insufficient_evidence": [r for r in data if r["label"] == "insufficient_evidence"],
    }
    for name, items in groups.items():
        value = sum(float(r["gate"]["S"]) for r in items) / len(items)
        mean_results[(seed, name)] = (len(items), value)
        expected_n, expected_value = EXPECTED["mean_s"][name]
        check(len(items) == expected_n and close(value, expected_value, 5e-7),
              f"mean S seed {seed} {name}", f"n={len(items)} mean={value:.6f}")
for name in EXPECTED["mean_s"]:
    check(len({round(mean_results[(seed, name)][1], 6) for seed in (1, 2, 3)}) == 1,
          f"mean S is identical across seeds for {name}",
          f"{mean_results[(1, name)][1]:.6f}")

conflict_markers = re.findall(r"\[SOURCE CONFLICT --- AUTHOR INPUT NEEDED:([^\]]*)\]", tex)
check(len(conflict_markers) == 1, "exactly one mean-S source-conflict marker is present",
      f"count={len(conflict_markers)}")
tex_outside_marker = re.sub(r"\[SOURCE CONFLICT --- AUTHOR INPUT NEEDED:[^\]]*\]", "", tex)
conflict_values = ("0.676", "0.856", "0.555", "0.653", "0.860", "0.542")
check(all(value not in tex_outside_marker for value in conflict_values),
      "conflicting and recomputed mean-S values appear only inside the marker",
      ", ".join(conflict_values))
check(tex.count("Mean archived $S$") == 1,
      "mean-S is described in exactly one manuscript sentence",
      f"count={tex.count('Mean archived $S$')}")
if conflict_markers:
    author_input(
        "mean archived gate score S",
        "submitted 0.676/0.856/0.555; archived predictions give 0.653/0.860/0.542; "
        "author must choose the intended statistic or confirm the recomputed values",
    )
else:
    check("mean-S author-input marker is absent", True)

# --- IE-subtype residual UAR -------------------------------------------------
print("\nIE-SUBTYPE RESIDUAL UAR (three seeds pooled)")
for subtype in ("missing_fact", "out_of_corpus", "partial_coverage"):
    passed = total = 0
    for seed in (1, 2, 3):
        data = jsonl(PRED / f"evidence_aware_test_seed{seed}.jsonl")
        items = [r for r in data if r["label"] == "insufficient_evidence" and r.get("ie_subtype") == subtype]
        total += len(items)
        passed += sum(bool(r["gate"]["passed"]) for r in items)
    expected_passed, expected_total, expected_uar = EXPECTED["residual_uar"][subtype]
    value = passed / total
    check(passed == expected_passed and total == expected_total and close(value, expected_uar, 5e-7),
          f"residual UAR {subtype}", f"{passed}/{total}={value:.6f}")

# --- H2 paired bootstrap -----------------------------------------------------
print("\nH2 PAIRED BOOTSTRAP (A UAR minus B UAR; 90 IE items; 10,000 draws; RNG 0)")
for seed in (1, 2, 3):
    data = {}
    for system in ("baseline", "prompted"):
        predictions = jsonl(PRED / f"{system}_test_seed{seed}.jsonl")
        data[system] = {r["id"]: int(r["label"] == "insufficient_evidence" and not r["is_abstention"])
                        for r in predictions}
    ids = [r["id"] for r in predictions if r["label"] == "insufficient_evidence"]
    diff = [data["baseline"][i] - data["prompted"][i] for i in ids]
    n = len(ids)
    rng = random.Random(0)
    values = sorted(sum(diff[rng.randrange(n)] for _ in range(n)) / n for _ in range(10000))
    got = (sum(diff) / n, values[250], values[9749])
    expected = EXPECTED["h2"][seed]
    check(n == 90 and all(close(a, b) for a, b in zip(got, expected)),
          f"H2 bootstrap seed {seed}", f"mean={got[0]:.6f} CI=[{got[1]:.6f},{got[2]:.6f}]")
check("[0.03,0.17]" in tex and "[0.04,0.17]" in tex,
      "manuscript prints the seed-specific H2 intervals", "[0.03,0.17] and [0.04,0.17]")

# --- live top-five agreement -------------------------------------------------
print("\nLIVE TOP-FIVE COMPARISON")
live = {r["id"]: r for r in jsonl(LIVE / "predictions.jsonl")}
arch = {r["id"]: r for r in jsonl(PRED / "evidence_aware_test_seed1.jsonl")}
sets = ordered = top1 = 0
for item_id, live_row in live.items():
    live_ids = [h["chunk_id"] for h in live_row["hits"]]
    arch_ids = [h["chunk_id"] for h in arch[item_id]["hits"]]
    sets += set(live_ids) == set(arch_ids)
    ordered += live_ids == arch_ids
    top1 += arch_ids[0] in live_ids
check((len(live), sets, ordered, top1) == EXPECTED["live"],
      "live top-five counts", f"n={len(live)} sets={sets} ordered={ordered} top1={top1}")

# --- manuscript structure, numbers, citations and placeholders ---------------
print("\nMANUSCRIPT STRUCTURE, NUMERIC TOKENS AND REFERENCES")
structure = (
    tex.count("\\section{"),
    tex.count("\\begin{table"),
    tex.count("\\begin{figure"),
    tex.count("\\begin{equation"),
    tex.count("\\cite{"),
)
check(structure == EXPECTED["structure"], "section/table/figure/equation/cite counts", str(structure))
number = re.compile(r"\d+(?:\.\d+)?")
orig_nums = set(number.findall(original))
rev_nums = set(number.findall(tex))
missing = sorted(orig_nums - rev_nums)
new = sorted(rev_nums - orig_nums)
check(not missing, "no original numeric token is missing", f"missing={missing}")
allowed_new = {"0.04", "0.542", "0.653", "0.859", "0.860"}
check(set(new) <= allowed_new, "new numeric tokens are limited to documented corrections",
      f"new={new}")

cited = set()
for group in re.findall(r"\\cite\{([^}]*)\}", tex):
    cited.update(k.strip() for k in group.split(","))
bib_keys = set(re.findall(r"@\w+\{([^,]+),", (TEX.parent / "refs.bib").read_text(encoding="utf-8")))
labels = set(re.findall(r"\\label\{([^}]+)\}", tex))
refs = set(re.findall(r"\\ref\{([^}]+)\}", tex))
check(len(cited) == EXPECTED["cited_keys"] and not (cited - bib_keys),
      "citation keys resolve", f"cited={len(cited)} missing={sorted(cited - bib_keys)}")
check(not (refs - labels), "reference labels resolve", f"labels={len(labels)} refs={len(refs)} "
      f"unresolved={sorted(refs - labels)}")

for placeholder in ("[SOURCE CONFLICT", "[AUTHOR INPUT NEEDED"):
    print(f"PLACEHOLDER  {placeholder}  count={tex.count(placeholder)}")
check(tex.count("[AUTHOR INPUT NEEDED") >= 1, "author-input placeholders are visible",
      "mean-S conflict and AI-use disclosure")

# --- result ------------------------------------------------------------------
failed = [label for ok, label, _ in checks if not ok]
print(f"\n{len(checks) - len(failed)}/{len(checks)} deterministic checks pass; {len(failed)} fail")
if author_inputs:
    print("AUTHOR INPUT STILL REQUIRED: " + "; ".join(author_inputs))
if failed or (args.enforce_author_decisions and author_inputs):
    raise SystemExit(1)
