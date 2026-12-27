"""Print an evidence log for the pooled mean gate score S in the paper.

Reads the released C (evidence_aware) test predictions for seeds 1-3 and
recomputes the three mean-S values printed in Section V-D:
  refused answerable, passed answerable, IE.
Nothing is read from the manuscript or from earlier reports.

    python src/mean_s_evidence.py > reports/mean_s_evidence_2026-12-27.txt
"""
from __future__ import annotations

import hashlib
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results" / "predictions"
SEEDS = (1, 2, 3)
FILES = [RES / f"evidence_aware_test_seed{s}.jsonl" for s in SEEDS]

print("Mean gate score S: evidence log (recomputed 2026-12-27)")
print("Paper sentence: 'Pooled mean S is 0.653 for refused answerable items,")
print("0.860 for passed ones and 0.542 for IE.'")
print()
print("Definition")
print("  S(q, E) = 0.8 * coverage_c + 0.2 * consistency_c  (w = (0.8, 0.2, 0.0), tau = 0.75)")
print("  Class rule: label == answerable and gate.passed == false -> refused answerable")
print("              label == answerable and gate.passed == true  -> passed answerable")
print("              label != answerable                          -> IE")
print("  Pooling: 3 seeds x 90 test questions per class (270 per class before decision split)")
print()
print("Input files (sha256)")
for path in FILES:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    print(f"  {path.relative_to(ROOT).as_posix()}  {digest}")
print()

rows = []
for seed, path in zip(SEEDS, FILES):
    for line in path.open(encoding="utf-8"):
        if line.strip():
            row = json.loads(line)
            row["_seed"] = seed
            rows.append(row)

groups = {"refused answerable": [], "passed answerable": [], "IE": []}
formula_error = 0.0
for row in rows:
    gate = row["gate"]
    S = gate["S"]
    check = 0.8 * gate["coverage_c"] + 0.2 * gate["consistency_c"]
    formula_error = max(formula_error, abs(S - check))
    if row["label"] == "answerable":
        key = "passed answerable" if gate["passed"] else "refused answerable"
    else:
        key = "IE"
    groups[key].append(S)

print("Pooled over seeds 1-3")
for key in ("refused answerable", "passed answerable", "IE"):
    values = groups[key]
    print(f"  {key:18s} n={len(values):3d}  mean={statistics.mean(values):.6f}  rounded={statistics.mean(values):.3f}")
print()
print("Per seed")
for seed in SEEDS:
    print(f"  seed {seed}")
    for key in ("refused answerable", "passed answerable", "IE"):
        values = []
        for row in rows:
            if row["_seed"] != seed:
                continue
            gate = row["gate"]
            if row["label"] == "answerable":
                row_key = "passed answerable" if gate["passed"] else "refused answerable"
            else:
                row_key = "IE"
            if row_key == key:
                values.append(gate["S"])
        print(f"    {key:18s} n={len(values):3d}  mean={statistics.mean(values):.6f}")
print()
print(f"Formula consistency: max |S - (0.8*coverage_c + 0.2*consistency_c)| = {formula_error:.2e}")
print("Panel counts: refused answerable = 28 per seed / 84 pooled; passed answerable = 62 per seed / 186 pooled;")
print("              IE = 90 per seed / 270 pooled.")
print()
print("Previous paper values 0.676 (refused), 0.856 (passed), 0.555 (IE) are not reproduced by these files.")
