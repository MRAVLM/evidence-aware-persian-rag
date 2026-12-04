"""Compare two versions of the manuscript: no number and no citation key may disappear.

    python revised/scripts/tex_guard.py old.tex new.tex

Prints the numeric tokens and the \\cite keys present in the old file but absent from the new one
(and the reverse).  A rewrite that reflows prose must keep every measured value and every source.
"""
from __future__ import annotations

import re
import sys

NUM = re.compile(r"\d+(?:\.\d+)?")
CITE = re.compile(r"\\cite\{([^}]*)\}")
DROP = re.compile(r"\\(?:begin|end)\{[^}]*\}|\\(?:cite|ref|label|includegraphics|bibliography|bibliographystyle)\{[^}]*\}")


def load(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def numbers(tex: str) -> list[str]:
    return NUM.findall(DROP.sub(" ", tex))


def cites(tex: str) -> set[str]:
    out: set[str] = set()
    for group in CITE.findall(tex):
        out.update(k.strip() for k in group.split(",") if k.strip())
    return out


def words(tex: str) -> int:
    body = re.sub(r"\\(?:begin|end)\{[^}]*\}", " ", tex)
    body = re.sub(r"\\[a-zA-Z]+", " ", body)
    return len(body.split())


def main() -> None:
    old, new = load(sys.argv[1]), load(sys.argv[2])
    on, nn = numbers(old), numbers(new)
    from collections import Counter

    lost = Counter(on) - Counter(nn)
    gained = Counter(nn) - Counter(on)
    print(f"numbers: old {len(on)} / new {len(nn)}; words: old {words(old)} / new {words(new)}")
    print("lost numbers:", dict(lost) or "none")
    print("gained numbers:", dict(gained) or "none")
    print("lost cites:", sorted(cites(old) - cites(new)) or "none")
    print("new cites:", sorted(cites(new) - cites(old)) or "none")


if __name__ == "__main__":
    main()
