"""Strict byte-only prefix redaction and verification against a private local backup.

Neither original paths nor original bytes belong in the public manifest. A missing
backup is a verification failure, never permission to trust a changed hash.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from pathlib import Path, PurePosixPath

TOKEN = b"<ROOT>"
PREFIX = re.compile(rb"(?:C:[\\/]+Users[\\/]+amir|H:[\\/]+code)", re.I)
BINARY_SUFFIXES = {".pdf", ".npy", ".npz", ".png", ".jpg", ".jpeg", ".gif", ".zip", ".exe", ".bundle"}
TOKEN_PATTERN = re.compile(rb"\bsk-[A-Za-z0-9_-]{20,}")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def text_bytes(data, name):
    if Path(name).suffix.lower() in BINARY_SUFFIXES or b"\0" in data:
        raise ValueError("Binary content must not be redacted")
    data.decode("utf-8-sig")


def structure(data, name):
    """Validate structured text without reserializing or normalizing a byte."""
    text_bytes(data, name)
    suffix = Path(name).suffix.lower()
    text = data.decode("utf-8-sig")
    if suffix == ".json":
        json.loads(text)
        return {"format": "json", "parsed": True}
    if suffix == ".jsonl":
        rows = [json.loads(line) for line in text.splitlines() if line.strip()]
        return {"format": "jsonl", "parsed": True, "records": len(rows)}
    if suffix == ".csv":
        rows = list(csv.reader(io.StringIO(text, newline=""), strict=True))
        return {"format": "csv", "rows_including_header": len(rows),
                "row_widths": [len(row) for row in rows]}
    return {"format": "text"}


def redact(data):
    return PREFIX.subn(TOKEN, data)


def manifest_entry(name, before, after):
    expected, count = redact(before)
    if not count or expected != after or PREFIX.search(after):
        raise ValueError("Not an exact two-prefix-only redaction")
    one, two = structure(before, name), structure(after, name)
    if one != two:
        raise ValueError("Structured record counts or widths changed")
    return {"path": name, "sha256_before": sha256(before), "sha256_after": sha256(after),
            "replacements": count, "bytes_before": len(before), "bytes_after": len(after),
            "structure_before_and_after": one}


def relative_path(name):
    if not isinstance(name, str) or "\\" in name:
        raise ValueError("Manifest path must be a repository-relative POSIX path")
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or not path.parts or ":" in name:
        raise ValueError("Unsafe manifest path")
    if path.as_posix() != name:
        raise ValueError("Noncanonical manifest path")
    return Path(*path.parts)


def verify_redaction_bytes(original, current, entry):
    """Verify an exact byte transformation; never accept newline changes implicitly."""
    name = entry["path"]
    relative_path(name)
    if sha256(current) != entry["sha256_after"] or sha256(original) != entry["sha256_before"]:
        raise ValueError("Current or private-backup SHA256 mismatch")
    if manifest_entry(name, original, current) != entry:
        raise ValueError("Manifest metadata or exact byte transformation mismatch")
    inverse, shifts = [], 0
    for match in PREFIX.finditer(original):
        offset = match.start() + shifts
        if current[offset:offset + len(TOKEN)] != TOKEN:
            raise ValueError("Inserted token missing at its verified offset")
        inverse.append((offset, match.group()))
        shifts += len(TOKEN) - len(match.group())
    restored = current
    for offset, prefix in reversed(inverse):
        restored = restored[:offset] + prefix + restored[offset + len(TOKEN):]
    if restored != original or sha256(restored) != entry["sha256_before"]:
        raise ValueError("Replacing inserted tokens did not reconstruct original bytes")
    return entry["sha256_before"]


def backup_original(backup, name):
    if backup is None:
        raise ValueError("Private pre-redaction backup was not supplied")
    path = relative_path(name)
    backup = Path(backup).resolve()
    original = (backup / path).resolve()
    if not original.is_relative_to(backup):
        raise ValueError("Manifest path escapes backup root")
    return original.read_bytes()


def verify_entry(root, backup, entry):
    """Verify hashes, exact substitution, then invert only newly inserted tokens."""
    root = Path(root).resolve()
    current = (root / relative_path(entry["path"])).resolve()
    if not current.is_relative_to(root):
        raise ValueError("Manifest path escapes repository root")
    return verify_redaction_bytes(backup_original(backup, entry["path"]), current.read_bytes(), entry)


def historical_crlf(data, name):
    """In-memory comparison only; never write or renormalize the index/worktree."""
    text_bytes(data, name)
    return data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")


def classify_historical_blob(name, data, expected_sha256, entry=None, backup=None):
    if data is None:
        return "unresolved"
    if sha256(data) == expected_sha256:
        return "exact"
    try:
        restored = historical_crlf(data, name)
    except (ValueError, UnicodeError):
        return "unresolved"
    if restored != data and sha256(restored) == expected_sha256:
        return "line-ending-only"
    if entry is None or entry["sha256_before"] != expected_sha256:
        return "unresolved"
    if entry["path"] != name:
        return "unresolved"
    for candidate, category in ((data, "verified redaction"),
                                (restored, "verified redaction + line-ending")):
        if sha256(candidate) == entry["sha256_after"]:
            try:
                verify_redaction_bytes(backup_original(backup, name), candidate, entry)
            except (OSError, ValueError, KeyError, UnicodeError):
                return "unresolved"
            return category
    return "unresolved"


def inventory(root, references, verified_before):
    """A redaction counts only if its verified original equals the historical hash."""
    exact, redacted, unresolved = [], [], []
    for name, expected in references.items():
        path = Path(root) / relative_path(name)
        if path.is_file() and sha256(path.read_bytes()) == expected:
            exact.append(name)
        elif verified_before.get(name) == expected:
            redacted.append(name)
        else:
            unresolved.append(name)
    return {"exact": exact, "verified_redactions": redacted, "unresolved": unresolved}
