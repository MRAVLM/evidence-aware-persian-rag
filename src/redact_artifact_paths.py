"""Logged path redaction for release artifacts; dry-run unless --apply is given.

No annotation or measurement values are changed. Every transformed file has its
old/new SHA256 recorded, including references from existing JSON hash manifests.
The original byte streams must already have an external pre-edit backup.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCOPES = tuple(ROOT / "results" / name for name in (
    "final_revision_2026-12-11", "live_e2e_2026-12-11_v1", "review_revision_2026-12-10_v3"))
# Avoid spelling private machine prefixes into exported logs. Match ordinary,
# forward-slash, JSON-escaped and doubly JSON-escaped separators.
PRIVATE = re.compile(rb"(?:C:(?:\\+|/)Users(?:\\+|/)amir|H:(?:\\+|/)code)", re.I)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def replacements():
    result = []
    for original, replacement in ((str(ROOT), "<ROOT>"), (str(ROOT.parent), "<ROOT>/.."),
                                  (str(Path.home()), "<ROOT>"),
                                  (str(ROOT.drive) + chr(92) + "code", "<ROOT>")):
        forms = {original, original.replace(chr(92), "/")}
        forms.update(original.replace(chr(92), chr(92) * n) for n in (2, 4))
        result.extend((x.encode("utf-8"), replacement.encode("utf-8")) for x in forms)
    return sorted(set(result), key=lambda pair: -len(pair[0]))


def redact(data):
    for old, new in replacements():
        data = re.sub(re.escape(old), lambda _: new, data, flags=re.I)
    return data


def scan():
    counts, hits = {}, []
    for folder in SCOPES:
        files = sorted(p for p in folder.rglob("*") if p.is_file())
        counts[folder.relative_to(ROOT).as_posix()] = len(files)
        for path in files:
            data = path.read_bytes()
            n = len(PRIVATE.findall(data))
            if n:
                hits.append({"path": path.relative_to(ROOT).as_posix(), "hits": n,
                             "bytes": len(data), "sha256": sha(data)})
    return {"scopes": counts, "files_with_hits": hits,
            "total_hits": sum(r["hits"] for r in hits)}


def protectors(digest):
    refs = []
    for path in sorted((ROOT / "results").rglob("*.json")):
        # The redaction log itself is not an original hash assertion.
        if "path_redaction" in path.name:
            continue
        data = path.read_bytes()
        if digest.encode("ascii") in data:
            refs.append(path.relative_to(ROOT).as_posix())
    return refs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--log", type=Path,
                        default=ROOT / "results/final_revision_2026-12-11/live_alignment_v2/path_redaction_log.json")
    args = parser.parse_args()
    before = scan()
    changes = []
    planned = []
    for item in before["files_with_hits"]:
        path = ROOT / item["path"]
        old = path.read_bytes()
        new = redact(old)
        if PRIVATE.search(new):
            raise SystemExit(f"unhandled private path encoding in {item['path']}")
        if path.suffix.lower() in (".npy", ".pdf"):
            raise SystemExit(f"binary artifact requires a format-specific review: {item['path']}")
        if path.suffix == ".json":
            # Redaction must not break JSON or modify its encoding.
            json.loads(new.decode("utf-8"))
        changes.append({"path": item["path"], "hits_removed": item["hits"],
                        "bytes_before": len(old), "bytes_after": len(new),
                        "sha256_before": sha(old), "sha256_after": sha(new),
                        "referenced_by_existing_json_hash_records": protectors(sha(old))})
        planned.append((path, new))
    result = {"operation": "path-only redaction; measurement and annotation values unchanged",
              "token": "<ROOT>", "token_scope": "repository and private user-home prefixes; not a runnable tool path",
              "originals": "external pre-edit backup, identifier persian_rag_live_alignment_20261211T182803",
              "hash_records": "old reference manifests are retained; this log records changed artifact bytes",
              "applied": args.apply, "before": before, "changes": changes}
    if args.apply:
        if args.log.exists():
            raise SystemExit("refusing to overwrite an existing redaction log")
        # Write the complete old/new record BEFORE modifying any referenced file.
        args.log.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        for path, data in planned:
            path.write_bytes(data)
        result["after"] = scan()
        args.log.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
