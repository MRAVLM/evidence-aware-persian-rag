"""Byte-level audit helpers; never infer labels, call models, or write CSV records."""
from __future__ import annotations

import csv
import hashlib
import io


TARGETS = (
    "annotation/labeling_sheet_coder1.csv",
    "annotation/labeling_sheet_dev_coder1.csv",
    "results/measurement_revision_v1/annotation/dev_all_systems_review.csv",
    "results/measurement_revision_v1/annotation/dev_B_canonical_plus_extra.csv",
)


def field_spans(data):
    """Return raw field byte ranges, respecting quoted newlines and doubled quotes."""
    start = i = 3 if data.startswith(b"\xef\xbb\xbf") else 0
    quoted = False
    row, rows = [], []
    while i < len(data):
        char = data[i]
        if char == 34:
            if quoted and i + 1 < len(data) and data[i + 1] == 34:
                i += 2
                continue
            if quoted or i == start:
                quoted = not quoted
        elif not quoted and char in (44, 10, 13):
            row.append((start, i))
            if char != 44:
                rows.append(row)
                row = []
                if char == 13 and i + 1 < len(data) and data[i + 1] == 10:
                    i += 1
            start = i + 1
        i += 1
    if quoted:
        raise ValueError("Unclosed quoted CSV field")
    if row or start < len(data):
        row.append((start, len(data)))
        rows.append(row)
    values = list(csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True))
    if len(rows) != len(values) or any(len(a) != len(b) for a, b in zip(rows, values)):
        raise ValueError("Byte spans disagree with the independent CSV reader")
    return values, rows


def clear_plan(data, expected_keys):
    """Produce bytes by replacing only explicitly authorised DEV field spans."""
    values, spans = field_spans(data)
    columns = values[0]
    label, key, split = (columns.index(c) for c in ("human_label", "key", "split"))
    replacements, seen = [], set()
    for row, raw in zip(values[1:], spans[1:]):
        if row[key] in expected_keys:
            if row[key] in seen or row[split] != "dev" or not row[label]:
                raise ValueError("Authorised keys must be unique, filled DEV rows")
            seen.add(row[key])
            a, b = raw[label]
            replacements.append((a, b, b'""' if data[a:b].startswith(b'"') else b""))
        elif row[label]:
            raise ValueError("Unexpected filled label outside authorised keys")
    if seen != set(expected_keys):
        raise ValueError("Authorised DEV key missing")
    result = data
    for a, b, replacement in reversed(replacements):
        result = result[:a] + replacement + result[b:]
    return result


def verify_clearing(before, after, expected_keys):
    """Reject any non-label byte change, including delimiters, BOM and line endings."""
    if clear_plan(before, expected_keys) != after:
        raise ValueError("Bytes differ outside the authorised field replacements")
    old, old_spans = field_spans(before)
    new, new_spans = field_spans(after)
    if old[0] != new[0] or len(old) != len(new):
        raise ValueError("CSV structure changed")
    columns = old[0]
    changes, column_bytes = [], {c: bytearray() for c in columns if c != "human_label"}
    for n, (one, two) in enumerate(zip(old[1:], new[1:]), 1):
        if len(one) != len(columns) or len(two) != len(columns):
            raise ValueError("CSV row width changed")
        record = dict(zip(columns, one))
        for j, column in enumerate(columns):
            a, b = old_spans[n][j]
            c, d = new_spans[n][j]
            if column != "human_label":
                if before[a:b] != after[c:d]:
                    raise ValueError(f"Other column changed: {column}")
                column_bytes[column].extend((b - a).to_bytes(8, "big") + before[a:b])
            elif one[j] != two[j]:
                if record["key"] not in expected_keys or record["split"] != "dev" or two[j]:
                    raise ValueError("Unexpected label change")
                changes.append({"key": record["key"], "column": column, "old": one[j], "new": two[j]})
    if len(changes) != len(expected_keys):
        raise ValueError("Wrong number of changed cells")
    label = columns.index("human_label")
    return {
        "before_sha256": hashlib.sha256(before).hexdigest(),
        "after_sha256": hashlib.sha256(after).hexdigest(),
        "filled_before": sum(bool(r[label]) for r in old[1:]),
        "filled_after": sum(bool(r[label]) for r in new[1:]),
        "changed_cells": changes,
        "all_other_bytes_identical": True,
        "other_columns_sha256_before_and_after": {
            c: hashlib.sha256(value).hexdigest() for c, value in column_bytes.items()
        },
        "column_hash_encoding": "ordered raw field bytes, each prefixed by its 8-byte big-endian length",
    }
