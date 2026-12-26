"""Regenerate data/splits/split_summary.json from the locked splits and compare.

The authoritative inputs are the released dev and test JSONL files plus the
archival construction totals in data/processed/dataset_summary.json. The
error-analysis counts are the construction total per stratum minus DEV minus
TEST. The checked-in summary must equal the regenerated object exactly.

Independent recalculation: this script builds the expected counts directly from
the raw JSONL rows and dataset_summary.json totals. It does not import or call
any generator code that may have produced the checked-in summary file.

    python src/check_split_summary.py
    python src/check_split_summary.py --write

The check exits 1 when the checked-in summary differs from the regenerated
summary. ``--write`` replaces the summary with the regenerated object.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SUMMARY = ROOT / "data/splits/split_summary.json"
DOMAINS = ("education", "it", "org")
LABELS = ("answerable", "insufficient_evidence")
EXPECTED_ROWS = {"dev": 90, "test": 180}
EXPECTED_TOTAL = 300


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_summary() -> tuple[dict, dict]:
    dataset = json.loads(
        (ROOT / "data/processed/dataset_summary.json").read_text(encoding="utf-8")
    )
    if dataset.get("n_total") != EXPECTED_TOTAL:
        raise SystemExit(f"FAIL  dataset n_total is {dataset.get('n_total')}, expected {EXPECTED_TOTAL}")

    rows: dict[str, list[dict]] = {}
    for split in ("dev", "test"):
        path = ROOT / f"data/splits/{split}.jsonl"
        data = read_jsonl(path)
        if len(data) != EXPECTED_ROWS[split]:
            raise SystemExit(f"FAIL  {split}.jsonl has {len(data)} rows, expected {EXPECTED_ROWS[split]}")
        for row in data:
            if row.get("split") != split:
                raise SystemExit(f"FAIL  {split}.jsonl row {row.get('id')} has split={row.get('split')!r}")
        ids = [row["id"] for row in data]
        if len(ids) != len(set(ids)):
            raise SystemExit(f"FAIL  {split}.jsonl has duplicate ids")
        rows[split] = data

    counts = {
        split: Counter((row["domain"], row["label"]) for row in data)
        for split, data in rows.items()
    }
    per_domain = dataset["per_domain"]
    strata = {}
    for domain in DOMAINS:
        for label in LABELS:
            key = f"{domain}|{label}"
            construction_total = per_domain.get(key)
            if construction_total is None:
                raise SystemExit(f"FAIL  dataset_summary.json lacks per_domain[{key!r}]")
            dev = counts["dev"][(domain, label)]
            test = counts["test"][(domain, label)]
            error_analysis = construction_total - dev - test
            strata[key] = {
                "dev": dev,
                "test": test,
                "error_analysis": error_analysis,
            }

    summary = {
        "seed": dataset["selection_seed"],
        "dev": len(rows["dev"]),
        "test": len(rows["test"]),
        "error_analysis": sum(v["error_analysis"] for v in strata.values()),
        "pilot_items_in_dev": sum(bool(row.get("pilot")) for row in rows["dev"]),
        "strata": strata,
    }
    sources = {
        "data/splits/dev.jsonl": sha256(ROOT / "data/splits/dev.jsonl"),
        "data/splits/test.jsonl": sha256(ROOT / "data/splits/test.jsonl"),
        "data/processed/dataset_summary.json": sha256(
            ROOT / "data/processed/dataset_summary.json"
        ),
    }
    return summary, sources


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", type=Path, default=DEFAULT_SUMMARY,
                        help="summary JSON to check or write (default: data/splits/split_summary.json)")
    parser.add_argument("--write", action="store_true",
                        help="write the regenerated summary instead of only checking")
    args = parser.parse_args()
    summary_path = args.summary if args.summary.is_absolute() else ROOT / args.summary

    canonical, sources = build_summary()
    print("Independent recalculation: expected counts built from raw DEV/TEST JSONL rows and dataset_summary.json totals (no generator code imported)")
    print(f"Inputs:")
    for path, digest in sources.items():
        print(f"  {path}  {digest}")
    display_summary = summary_path.relative_to(ROOT) if summary_path.is_relative_to(ROOT) else summary_path
    print(f"Summary: {display_summary.as_posix()}")

    if args.write:
        summary_path.write_text(
            json.dumps(canonical, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print("WROTE regenerated split summary")
        print(f"sha256: {sha256(summary_path)}")
        return 0

    if not summary_path.exists():
        print(f"FAIL  summary is missing: {summary_path}")
        return 1
    checked = json.loads(summary_path.read_text(encoding="utf-8"))
    if checked != canonical:
        print("FAIL  checked-in split summary differs from the locked dev/test splits")
        for key in sorted(set(canonical) | set(checked)):
            if canonical.get(key) != checked.get(key):
                if key == "strata":
                    for stratum in sorted(set(canonical["strata"]) | set(checked["strata"])):
                        left = canonical["strata"].get(stratum)
                        right = checked["strata"].get(stratum)
                        if left != right:
                            print(f"  strata[{stratum}]: regenerated={left} checked={right}")
                else:
                    print(f"  {key}: regenerated={canonical.get(key)!r} checked={checked.get(key)!r}")
        print(f"sha256: {sha256(summary_path)}")
        return 1

    print("PASS  checked-in split summary equals the regenerated summary")
    print(f"sha256: {sha256(summary_path)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
