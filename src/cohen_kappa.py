"""Cohen's kappa between the two coders of the labelling sheet, plus a check for CI.

The sheet is blind on purpose: it carries the question and the system's output, and it has
no ``model_suggested_label`` column, so a coder is not anchored by the model's suggestion.
``human_label`` is written by the coder and by nobody else; this script only reads it.

Two sheet pairs ship: the full 34 rows, and the 15 development rows alone, because the
policy has to be written on development before test is looked at.

    python src/cohen_kappa.py --validate      # structure of the 34-row pair; this is what CI runs
    python src/cohen_kappa.py                 # agreement on the 34-row pair
    python src/cohen_kappa.py --dev           # agreement on the 15 development rows only
    python src/cohen_kappa.py --model         # also compare coder 1 with the model's suggestions

Nothing is written. Once both sheets are filled, copy the finished column into the released
queue by hand if you want it published beside ``model_suggested_label``.
"""
from __future__ import annotations

import argparse
import csv
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
ANN = ROOT / "annotation"
SHEETS = (ANN / "labeling_sheet_coder1.csv", ANN / "labeling_sheet_coder2.csv")
DEV_SHEETS = (ANN / "labeling_sheet_dev_coder1.csv", ANN / "labeling_sheet_dev_coder2.csv")
EXPECTED = {SHEETS: 34, DEV_SHEETS: 15}
LABELS = ("pure_abstain", "hybrid_answer", "answer_only")
COLUMNS = ["key", "split", "id", "seed", "question", "output", "human_label", "notes"]


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        return reader.fieldnames or [], list(reader)


def validate(sheets=SHEETS):
    expected = EXPECTED[sheets]
    problems: list[str] = []
    keysets: list[list[str]] = []
    for path in sheets:
        if not path.exists():
            problems.append(f"{path.name}: missing")
            continue
        cols, rows = read(path)
        if cols != COLUMNS:
            problems.append(f"{path.name}: columns {cols} differ from {COLUMNS}")
        if len(rows) != expected:
            problems.append(f"{path.name}: {len(rows)} rows, expected {expected}")
        if "model_suggested_label" in cols or "observed_shape" in cols:
            problems.append(f"{path.name}: the sheet must stay blind (no suggestion or shape column)")
        for r in rows:
            key = f"{r['split']}:prompted:{r['seed']}:{r['id']}"
            if r["key"] != key:
                problems.append(f"{path.name}: key {r['key']!r} should be {key!r}")
            label = (r.get("human_label") or "").strip()
            if label and label not in LABELS:
                problems.append(f"{path.name}: {r['key']} has {label!r}, allowed: {', '.join(LABELS)}")
            if not (r.get("output") or "").strip():
                problems.append(f"{path.name}: {r['key']} has no output to label")
        keysets.append([r["key"] for r in rows])

    if len(keysets) == 2 and keysets[0] != keysets[1]:
        problems.append("the two sheets do not hold the same rows in the same order")

    if problems:
        for p in problems:
            print("FAIL ", p)
        return 1
    filled = 0
    for path in sheets:
        _, rows = read(path)
        filled += sum(1 for r in rows if (r.get("human_label") or "").strip())
    print(f"PASS  two sheets of {expected} rows, keys aligned, labels in the allowed set; "
          f"{filled} cell(s) filled so far")
    return 0


def kappa(a, b):
    """Unweighted Cohen's kappa with its standard error and a normal-approximation CI."""
    n = len(a)
    agree = sum(1 for x, y in zip(a, b) if x == y) / n
    observed: dict[tuple[str, str], int] = {}
    for x, y in zip(a, b):
        observed[(x, y)] = observed.get((x, y), 0) + 1
    pa = {lab: sum(1 for x in a if x == lab) / n for lab in LABELS}
    pb = {lab: sum(1 for y in b if y == lab) / n for lab in LABELS}
    chance = sum(pa[lab] * pb[lab] for lab in LABELS)
    if chance >= 1.0:
        return agree, chance, float("nan"), float("nan"), float("nan"), observed
    k = (agree - chance) / (1 - chance)
    se = math.sqrt(agree * (1 - agree) / (n * (1 - chance) ** 2))
    return agree, chance, k, se, k - 1.96 * se, observed


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--validate", action="store_true", help="check the sheets' structure and exit")
    ap.add_argument("--dev", action="store_true", help="use the 15 development rows only")
    ap.add_argument("--model", action="store_true", help="also compare coder 1 with the model suggestions")
    args = ap.parse_args()
    sheets = DEV_SHEETS if args.dev else SHEETS

    if args.validate:
        return validate(sheets)

    missing = [p.name for p in sheets if not p.exists()]
    if missing:
        print(f"missing sheet(s): {', '.join(missing)}")
        return 1

    _, one = read(sheets[0])
    _, two = read(sheets[1])
    by_key_two = {r["key"]: r for r in two}
    paired = [(r, by_key_two[r["key"]]) for r in one
              if (r.get("human_label") or "").strip() and (by_key_two[r["key"]].get("human_label") or "").strip()]

    scope = "development rows" if args.dev else "all rows"
    print(f"{scope}: {len(one)} in sheet; labelled by both coders: {len(paired)}")
    if len(paired) < 2:
        print("need at least two double-labelled rows to compute kappa; nothing to report yet")
        return 1

    a = [r["human_label"].strip() for r, _ in paired]
    b = [r["human_label"].strip() for _, r in paired]
    agree, chance, k, se, lo, observed = kappa(a, b)

    print(f"observed agreement  {agree:.4f}  ({round(agree * len(paired))}/{len(paired)})")
    print(f"chance agreement    {chance:.4f}")
    print(f"Cohen's kappa       {k:.4f}  (SE {se:.4f}, 95% CI {lo:+.4f}..{k + 1.96 * se:+.4f})")
    print("\nconfusion (rows = coder 1, columns = coder 2):")
    print(f"  {'':14s}" + "".join(f"{lab:>15s}" for lab in LABELS))
    for lab_a in LABELS:
        print(f"  {lab_a:14s}" + "".join(f"{observed.get((lab_a, lab_b), 0):>15d}" for lab_b in LABELS))

    disagreements = [(r["key"], r["human_label"].strip(), s["human_label"].strip()) for r, s in paired
                     if r["human_label"].strip() != s["human_label"].strip()]
    print(f"\ndisagreements: {len(disagreements)}")
    for key, x, y in disagreements:
        print(f"  {key:34s} coder1 {x:14s} coder2 {y:14s}")

    if args.model:
        sys.path.insert(0, str(ROOT))
        from src.label_suggestions import SUGGESTED

        triples = [(r, SUGGESTED.get((r["split"], r["id"], int(r["seed"])))) for r, _ in paired]
        triples = [(r, s) for r, s in triples if s]
        if triples:
            a = [r["human_label"].strip() for r, _ in triples]
            b = [s for _, s in triples]
            agree, chance, k, se, lo, _ = kappa(a, b)
            print(f"\ncoder 1 vs model_suggested_label on {len(triples)} rows: "
                  f"agreement {agree:.4f}, kappa {k:.4f} (SE {se:.4f})")
        else:
            print("\nno model suggestion to compare against")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
