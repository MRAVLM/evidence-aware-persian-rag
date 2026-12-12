"""Read-only audit of the review supplement; no model calls, downloads or writes.

Run from the repository root: python -m src.check_review_supplement
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import subprocess
from pathlib import Path

from .local_validation import messages_for, verdict
from .review_supplement import (DEFAULT_OUT, ROOT, digest, fit_relevance, ie_group,
                                indexed, jl, relevance_accept)
from .strict_lenient import bare_refusal
from .verified_path_redaction import classify_historical_blob, inventory, verify_entry
from .authorized_edit_audit import classify as classify_authorized


def js(path):
    return json.loads(path.read_text(encoding="utf-8"))


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def staged_history_audit(references, manifest, blob_reader, backup=None, authorized=None,
                         original_backup=None):
    """Classify historical hashes using exactly the bytes that would be committed.

    CRLF is the repository's historical byte form. Git's Windows index may hold LF
    for a worktree file, so this audit reports the normalized class explicitly rather
    than silently treating it as exact.
    """
    redactions = {e["path"]: e for e in manifest["files"]}
    if len(redactions) != len(manifest["files"]) or manifest.get("schema") != 1 or manifest.get("token") != "<ROOT>":
        raise ValueError("Invalid or duplicate redaction-manifest entries")
    if authorized is not None:
        entries = {e["path"]: e for e in authorized["files"]}
        if (len(entries) != len(authorized["files"]) or authorized.get("schema") != 1
                or authorized.get("historical_manifest_sha256") is None):
            raise ValueError("Invalid authorized-edits manifest")
        groups = {key: [] for key in ("exact", "redaction", "line-ending-only",
                                      "redaction+line-ending", "authorized cell edit",
                                      "updated ledger", "excluded by design", "unresolved")}
        for name, expected in references.items():
            try:
                category = classify_authorized(name, blob_reader(name), expected, entries.get(name),
                                               redactions.get(name), original_backup)
            except (OSError, ValueError, KeyError, UnicodeError) as exc:
                category = "unresolved"
                print(f"REJECT  {name}: {type(exc).__name__}; byte proof failed")
            groups[category].append(name)
        for category, names in groups.items():
            print(f"{category}: {len(names)}")
            for name in names:
                print(f"  {name}")
        complete = sum(map(len, groups.values())) == len(references)
        ok = complete and not groups["unresolved"]
        print(f"{'PASS' if ok else 'FAIL'}  index historical categories: "
              f"{sum(map(len, groups.values()))}/{len(references)} classified; "
              f"unresolved={len(groups['unresolved'])}")
        return groups, ok
    groups = {key: [] for key in ("exact", "verified redaction", "line-ending-only",
                                  "verified redaction + line-ending", "unresolved")}
    for name, expected in references.items():
        data = blob_reader(name)
        category = classify_historical_blob(name, data, expected, redactions.get(name), backup)
        groups[category].append(name)
    for key, names in groups.items():
        print(f"{key}: {len(names)}")
        for name in names:
            print(f"  {name}")
    expected_unresolved = {
        "results/measurement_revision_v1/annotation/dev_all_systems_review.csv",
        "results/measurement_revision_v1/annotation/dev_B_canonical_plus_extra.csv",
        "results/measurement_revision_v1/article_revision_log.md",
        "results/measurement_revision_v1/stage_status.csv",
    }
    ok = set(groups["unresolved"]) == expected_unresolved
    print(f"historical staged classification: {len(groups['exact'])} exact + "
          f"{len(groups['verified redaction'])} verified redaction + "
          f"{len(groups['line-ending-only'])} line-ending-only + "
          f"{len(groups['verified redaction + line-ending'])} verified redaction + line-ending "
          f"+ {len(groups['unresolved'])} unresolved = {sum(map(len, groups.values()))}/{len(references)}")
    print(f"{'PASS' if ok else 'FAIL'}  unresolved set equals exactly the four authorised non-redaction changes")
    return groups, ok


def index_blob(name):
    result = subprocess.run(["git", "show", ":" + name], cwd=ROOT, capture_output=True)
    if result.returncode:
        if result.returncode != 128:
            raise RuntimeError("Could not read index blob: " + name)
        return None
    return result.stdout


def audit(package, redaction_backup=None, redaction_manifest=None):
    checks = []

    def check(condition, name):
        checks.append(bool(condition))
        print(f"{'PASS' if condition else 'FAIL'}  {name}")

    before = js(package / "historical_inputs_sha256.json")
    manifest_path = redaction_manifest or ROOT / "results/final_revision_2026-12-11/redaction_manifest.json"
    verified_before = {}
    if manifest_path.is_file():
        manifest = js(manifest_path)
        entries = manifest["files"]
        names = [entry["path"] for entry in entries]
        if manifest.get("schema") != 1 or manifest.get("token") != "<ROOT>" or len(names) != len(set(names)):
            raise ValueError("Invalid or duplicate redaction-manifest entries")
        print("\nexpected redaction mismatches (private backup and exact inversion required):")
        for entry in entries:
            name = entry["path"]
            try:
                verified_before[name] = verify_entry(ROOT, redaction_backup, entry)
            except (OSError, ValueError, KeyError, UnicodeError) as exc:
                check(False, f"expected redaction mismatch {name}: {type(exc).__name__}; not accepted")
            else:
                check(True, f"expected redaction mismatch {name}: after SHA256 and restored original bytes agree")
    history = inventory(ROOT, before, verified_before)
    exact, redacted, changed = history["exact"], history["verified_redactions"], history["unresolved"]
    check(not changed, f"historical input hashes: {len(exact)} exact + {len(redacted)} verified redactions"
          f" = {len(exact) + len(redacted)}/{len(before)}; changed={changed}")
    data = indexed(jl(ROOT / "data/splits/test.jsonl"))
    groups = {name: {i for i, d in data.items() if d["label"] == "insufficient_evidence" and ie_group(d) == name}
              for name in ("search_note_only", "absent_term_list")}
    groups["all_ie"] = groups["search_note_only"] | groups["absent_term_list"]
    ids = js(package / "ie_subset_ids.json")
    check(all(set(ids[g]) == values for g, values in groups.items())
          and [len(groups[g]) for g in ("search_note_only", "absent_term_list")] == [52, 38],
          "subgroup IDs match dataset metadata (52/38), no score-based selection")
    policy = fit_relevance()
    check(policy == js(package / "relevance_dev_lock.json"), "DEV-only relevance policy reproduces")
    metrics = csv_rows(package / "ie_subset_metrics.csv")
    expected_keys = {(seed, definition, system, group) for seed in (1, 2, 3)
                     for definition in ("lenient_archived", "strict_text_rule")
                     for system in ("baseline", "prompted", "evidence_aware", "relevance_dev_frozen")
                     for group in groups}
    keys = [(int(r["seed"]), r["definition"], r["system"], r["group"]) for r in metrics]
    check(len(keys) == len(set(keys)) and set(keys) == expected_keys, "all 72 subgroup metric rows present once")
    predictions = {(seed, system): indexed(jl(ROOT / f"results/predictions/{system}_test_seed{seed}.jsonl"))
                   for seed in (1, 2, 3) for system in ("baseline", "prompted", "evidence_aware")}
    correct = True
    for row in metrics:
        seed, definition, system, group = int(row["seed"]), row["definition"], row["system"], row["group"]
        source = predictions[seed, "baseline" if system == "relevance_dev_frozen" else system]
        accepted = {i: not (p["is_abstention"] if definition == "lenient_archived" else bare_refusal(p["output"]))
                    and (system != "relevance_dev_frozen" or relevance_accept(p["hits"], policy))
                    for i, p in source.items()}
        ni = sum(accepted[i] for i in groups[group])
        na = sum(accepted[i] for i, d in data.items() if d["label"] == "answerable")
        correct &= (int(row["answered_ie"]) == ni and int(row["n_ie"]) == len(groups[group])
                    and math.isclose(float(row["uar"]), ni / len(groups[group]))
                    and int(row["answered_answerable"]) == na and int(row["answerable_reference_n"]) == 90
                    and math.isclose(float(row["coverage_all_answerable"]), na / 90))
    check(correct, "subgroup UAR/coverage recomputed from archived outputs, all seeds and both rules")

    import yaml

    config = yaml.safe_load((ROOT / "configs/config.yaml").read_text(encoding="utf-8"))
    corpus = {c["chunk_id"]: c for c in jl(ROOT / "data/processed/corpus.jsonl")}
    for seed, expected_matches in ((1, 74), (2, 76), (3, 74)):
        folder = package / f"fresh_C_frozen_retrieval_seed{seed}"
        protocol, summary = js(folder / "protocol.json"), js(folder / "summary.json")
        fresh = indexed(jl(folder / "predictions.jsonl"))
        check(set(fresh) == set(data), f"fresh C seed {seed}: 180 unique dataset IDs")
        passed = [r for r in fresh.values() if r["generation_executed"]]
        check(len(passed) == 78 == summary["actual_generation_calls"]
              and all(r["ollama_call"]["response"]["done"] for r in passed),
              f"fresh C seed {seed}: 78 completed generation records, excluding warm-up")
        matches = sum(r["output"] == predictions[seed, "baseline"][r["id"]]["output"] for r in passed)
        check(matches == expected_matches == summary["exact_match_archived_A"],
              f"fresh C seed {seed}: {matches}/78 exact archived-A matches")
        check(all(r["gate_passed"] == predictions[1, "evidence_aware"][i]["gate"]["passed"]
                  and r["generation_executed"] == r["gate_passed"] and not r["generation_reused"]
                  and r["strict_text_abstention"] == bare_refusal(r["output"])
                  for i, r in fresh.items())
              and [sum(not r["strict_text_abstention"] for r in fresh.values() if r["label"] == label)
                   for label in ("answerable", "insufficient_evidence")] == [62, 16],
              f"fresh C seed {seed}: frozen gate, 62/90 answerable and 16/90 IE answered")
        check(all(r["ollama_call"]["request"]["messages"] == messages_for(data[r["id"]]["question"],
                  predictions[1, "evidence_aware"][r["id"]]["hits"], corpus, config) for r in passed),
              f"fresh C seed {seed}: every saved prompt matches source question and retrieved chunks")
        check(not protocol["end_to_end_C"] and not protocol["gate_features_recomputed"]
              and not protocol["retrieval_recomputed"] and not protocol["memory_measured"]
              and all(digest(ROOT / name) == value for name, value in protocol["source_sha256"].items()),
              f"fresh C seed {seed}: declared scope and unchanged source hashes")

    design = js(package / "human_review/sample_design.json")
    judge_sheet = csv_rows(package / "human_review/judge_coder1.csv")
    private = {r["sample_id"]: r for r in js(package / "private_do_not_share_with_coders/judge_key.json")}
    check(len(judge_sheet) == 50 and design["population_unique_answers"] == 167
          and len({(private[r["sample_id"]]["id"], r["system_answer"]) for r in judge_sheet}) == 50,
          "judge sample contains 50 unique question/answer pairs, frame size 167")
    for task, field in (("judge", "human_verdict"), ("dataset", "human_label")):
        sheets = [csv_rows(package / f"human_review/{task}_coder{coder}.csv") for coder in (1, 2)]
        check(all(len(rows) == 50 and all(not r[field] and not r["annotator_id"] for r in rows)
                  and not {"id", "system", "seed", "archived_verdict", "original_label", "model_suggested_label"} & set(rows[0])
                  for rows in sheets), f"{task} sheets: two masked 50-row queues, human labels still empty")
    folder = package / "masked_qwen3b_judge"
    results, summary = jl(folder / "verdicts.jsonl"), js(folder / "summary.json")
    check({r["sample_id"] for r in results} == set(private) and len(results) == 50
          and all(r["answer_correct"] == verdict(r["raw_verdict"]) and r["answer_correct"] in (0, 1) for r in results),
          "second-model run: 50 unique, valid verdicts reproduced from raw text")
    a = [private[r["sample_id"]]["archived_verdict"] for r in results]
    b = [r["answer_correct"] for r in results]
    agreement = sum(x == y for x, y in zip(a, b)) / 50
    pa, pb = sum(a) / 50, sum(b) / 50
    chance = pa * pb + (1 - pa) * (1 - pb)
    kappa = (agreement - chance) / (1 - chance)
    confusion = {f"{x}{y}": sum(u == x and v == y for u, v in zip(a, b)) for x in (0, 1) for y in (0, 1)}
    check(agreement == summary["agreement"] == .54 and sum(a) == 45 and sum(b) == 22
          and math.isclose(kappa, summary["cohen_kappa"]) and confusion == summary["confusion"],
          f"judge comparison recomputed: 27/50 agreement; kappa={kappa:.6f}; accepts 45/50 vs 22/50")
    by_sample = {r["sample_id"]: r for r in judge_sheet}
    template = js(folder / "protocol.json")["template"]
    check(all(r["ollama_call"]["request"]["messages"] == [{"role": "user", "content": template.format(
          question=by_sample[r["sample_id"]]["question"], gold_answer=by_sample[r["sample_id"]]["reference_answer"],
          evidence=by_sample[r["sample_id"]]["reference_evidence"], answer=by_sample[r["sample_id"]]["system_answer"])}]
          for r in results), "judge prompts contain only masked question, reference, evidence and answer")
    print(f"\n{sum(checks)}/{len(checks)} review-supplement checks pass")
    return all(checks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--redaction-backup", type=Path,
                        help="Private pre-redaction originals directory; never committed or distributed")
    parser.add_argument("--redaction-manifest", type=Path,
                        help="Optional manifest path; the current release manifest is used by default")
    parser.add_argument("--index-history-only", action="store_true",
                        help="Classify historical inputs from index blobs without changing line endings")
    parser.add_argument("--original-backup", type=Path,
                        help="Private original files whose SHA256 equals each historical reference")
    parser.add_argument("--authorized-edits-manifest", type=Path,
                        help="Optional exact-hash author-approved cells/ledger/exclusion manifest")
    args = parser.parse_args()
    if args.index_history_only:
        reference_name = (args.package.resolve() / "historical_inputs_sha256.json").relative_to(ROOT).as_posix()
        manifest_name = (args.redaction_manifest or ROOT / "results/final_revision_2026-12-11/redaction_manifest.json").resolve().relative_to(ROOT).as_posix()
        reference_data, manifest_data = index_blob(reference_name), index_blob(manifest_name)
        if reference_data is None or manifest_data is None:
            raise SystemExit("Missing staged historical/redaction manifest; no hash accepted")
        authorized_path = args.authorized_edits_manifest or ROOT / "results/final_revision_2026-12-11/authorized_edits_manifest.json"
        authorized_data = index_blob(authorized_path.resolve().relative_to(ROOT).as_posix())
        authorized = json.loads(authorized_data) if authorized_data is not None else None
        if authorized is not None:
            from .verified_path_redaction import sha256
            if authorized["historical_manifest_sha256"] != sha256(reference_data):
                raise SystemExit("Staged historical reference manifest differs from author-approved hash")
        _, ok = staged_history_audit(json.loads(reference_data), json.loads(manifest_data),
                                     index_blob, args.redaction_backup, authorized, args.original_backup)
        raise SystemExit(0 if ok else 1)
    raise SystemExit(0 if audit(args.package, args.redaction_backup, args.redaction_manifest) else 1)


if __name__ == "__main__":
    main()
