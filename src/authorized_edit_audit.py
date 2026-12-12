"""Verify author-approved CSV cells and historical byte layouts from private backups.

Index newline conversion is recognized only by exact reproduction from the known
original. A current digest alone is never proof that a cell edit was authorized.
"""
from __future__ import annotations

import re

from .dev_label_audit import field_spans
from .verified_path_redaction import (backup_original, relative_path, sha256,
                                      verify_redaction_bytes)

DEV_KEYS = frozenset("dev:prompted:1:" + name for name in (
    "pilot_004", "pilot_006", "pilot_016", "pilot_017", "pilot_037", "edu1_005",
    "org1_050", "edu2_035", "edu1_024", "edu2_029", "it1_034", "edu1_039",
    "it2_044", "edu1_042", "it1_018"))
SUGGESTIONS = {
    ("dev:prompted:1:org1_050", "model_suggested_label"): "pure_abstain",
    ("test:prompted:1:org2_044", "model_suggested_label"): "hybrid_answer",
}
LEDGERS = frozenset(("results/measurement_revision_v1/article_revision_log.md",
                     "results/measurement_revision_v1/stage_status.csv"))
EXCLUDED = "results/review_revision_2026-12-10_v2/private_do_not_share_with_coders/judge_key.json"
COUNTERPARTS = frozenset((
    "results/measurement_revision_v1/annotation/dev_all_systems_review.csv",
    "results/measurement_revision_v1/annotation/dev_B_canonical_plus_extra.csv",
    "results/measurement_revision_v1/annotation/test_all_systems_review.csv",
    "results/measurement_revision_v2_rerun/annotation/dev_B_canonical_plus_extra.csv",
    "results/measurement_revision_v2_rerun/annotation/dev_all_systems_review.csv",
    "results/measurement_revision_v2_rerun/annotation/test_B_canonical_plus_extra.csv",
    "results/measurement_revision_v2_rerun/annotation/test_all_systems_review.csv"))


def git_lf(data):
    """Comparison only: Git's observed CRLF-to-LF transform, not a file rewrite."""
    return data.replace(b"\r\n", b"\n")


def recover_layout(data, template):
    """Restore only the template's proven CRLF/LF layout; every other byte must agree."""
    if data == template:
        return data
    if data != git_lf(template):
        raise ValueError("Index differs beyond the backed-up newline layout")
    pieces, cursor, offset = [], 0, 0
    for match in re.finditer(b"\r\n|\n", template):
        length = match.start() - cursor
        # Match spans in the normalized index by length, not by text decoding.
        if data[offset:offset + length] != template[cursor:match.start()]:
            raise ValueError("Non-newline bytes disagree")
        pieces.extend((data[offset:offset + length], match.group()))
        offset += length + 1
        cursor = match.end()
    pieces.append(data[offset:])
    restored = b"".join(pieces)
    if restored != template or git_lf(restored) != data:
        raise ValueError("Original mixed newline layout was not reconstructed")
    return restored


def _allowed(change):
    key, column, before, after = (change[k] for k in ("key", "column", "before", "after"))
    if column == "human_label":
        return key in DEV_KEYS and before in {"pure_abstain", "hybrid_answer", "answer_only"} and after == ""
    return (key, column) in SUGGESTIONS and after == SUGGESTIONS[(key, column)]


def _field_bytes(value, quoted):
    data = value.encode("utf-8")
    return b'"' + data.replace(b'"', b'""') + b'"' if quoted else data


def apply_cells(original, changes):
    values, spans = field_spans(original)
    columns = values[0]
    key_column = columns.index("key")
    rows = {row[key_column]: n for n, row in enumerate(values[1:], 1)}
    if len(rows) != len(values) - 1:
        raise ValueError("Duplicate row key")
    replacements, seen = [], set()
    for change in changes:
        if set(change) != {"key", "column", "before", "after"} or not _allowed(change):
            raise ValueError("Cell is outside the explicit author authorization")
        identity = (change["key"], change["column"])
        if identity in seen:
            raise ValueError("Duplicate cell edit")
        seen.add(identity)
        i, j = rows[change["key"]], columns.index(change["column"])
        if values[i][j] != change["before"] or change["before"] == change["after"]:
            raise ValueError("Original cell does not match recorded before value")
        a, b = spans[i][j]
        quoted = original[a:b].startswith(b'"')
        replacements.append((a, b, _field_bytes(change["after"], quoted)))
    result = original
    for a, b, replacement in sorted(replacements, reverse=True):
        result = result[:a] + replacement + result[b:]
    return result


def reverse_cells(current, original, changes):
    old_values, old_spans = field_spans(original)
    new_values, new_spans = field_spans(current)
    if old_values[0] != new_values[0] or len(old_values) != len(new_values):
        raise ValueError("CSV layout changed")
    columns = old_values[0]
    key_column = columns.index("key")
    old_rows = {row[key_column]: i for i, row in enumerate(old_values[1:], 1)}
    new_rows = {row[key_column]: i for i, row in enumerate(new_values[1:], 1)}
    if list(old_rows) != list(new_rows):
        raise ValueError("CSV keys or order changed")
    replacements = []
    for change in changes:
        key, column = change["key"], change["column"]
        i, j = new_rows[key], columns.index(column)
        if new_values[i][j] != change["after"]:
            raise ValueError("Current cell does not match recorded after value")
        a, b = new_spans[i][j]
        x, y = old_spans[old_rows[key]][j]
        replacements.append((a, b, original[x:y]))
    result = current
    for a, b, replacement in sorted(replacements, reverse=True):
        result = result[:a] + replacement + result[b:]
    if result != original:
        raise ValueError("Inverse cell substitutions do not reproduce original bytes")


def classify(name, data, expected, entry, redaction, backup):
    """Return a disjoint category only after all applicable byte proofs succeed."""
    relative_path(name)
    if name == EXCLUDED:
        if (data is None and entry and entry["path"] == name
                and entry["kind"] == "excluded by design" and not entry["changed_cells"]):
            original = backup_original(backup, name)
            if sha256(original) == expected == entry["sha256_original"] and entry["sha256_index"] is None:
                return "excluded by design"
        return "unresolved"
    if data is None:
        return "unresolved"
    if sha256(data) == expected:
        return "exact"
    original = backup_original(backup, name)
    if sha256(original) != expected:
        raise ValueError("Original backup does not match the immutable historical manifest")
    if entry is not None:
        if entry["path"] != name or entry["sha256_original"] != expected or entry["sha256_index"] != sha256(data):
            return "unresolved"
        if entry["kind"] == "updated ledger":
            return "updated ledger" if name in LEDGERS and not entry["changed_cells"] else "unresolved"
        if name not in COUNTERPARTS or entry["kind"] != "authorized cell edit":
            return "unresolved"
        changes = entry["changed_cells"]
        planned = apply_cells(original, changes)
        if data != planned and data != git_lf(planned):
            return "unresolved"
        restored = recover_layout(data, planned)
        reverse_cells(restored, original, changes)
        return "authorized cell edit" if changes else "line-ending-only"
    if data == git_lf(original):
        recover_layout(data, original)
        return "line-ending-only"
    if redaction and redaction["sha256_before"] == expected:
        from .verified_path_redaction import redact
        planned, _ = redact(original)
        if data == planned or data == git_lf(planned):
            restored = recover_layout(data, planned)
            verify_redaction_bytes(original, restored, redaction)
            return "redaction" if data == planned else "redaction+line-ending"
    return "unresolved"
