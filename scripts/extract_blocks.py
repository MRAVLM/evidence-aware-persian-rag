"""Walk paper_en.tex and print one key per translatable block, in document order.

The Persian source (fa_content.tex) is keyed with the same identifiers, so both Persian
outputs are assembled from one English source and one Persian source; nothing is retyped.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEX = (ROOT / "revised" / "paper_en.tex").read_text(encoding="utf-8")
BODY = TEX.split(r"\begin{document}")[1].split(r"\bibliographystyle")[0]
CHUNKS = [c.strip() for c in re.split(r"\n\s*\n", BODY) if c.strip()]


def walk():
    out = []
    for ch in CHUNKS:
        rest = ch
        while True:
            m = re.match(r"\\(section|subsection)\{([^}]*)\}", rest)
            if not m:
                break
            out.append((f"{m.group(1)[:3]}:{m.group(2)}", m.group(0)))
            rest = rest[m.end():].strip()
        if not rest:
            continue
        if rest.startswith(r"\begin{abstract}"):
            body = re.sub(r"\\begin\{abstract\}|\\end\{abstract\}", "", rest).strip()
            out.append(("abstract", body))
        elif rest.startswith(r"\begin{IEEEkeywords}"):
            body = re.sub(r"\\begin\{IEEEkeywords\}|\\end\{IEEEkeywords\}", "", rest).strip()
            out.append(("keywords", body))
        elif rest.startswith(r"\begin{"):
            out.append(("raw", rest))
        elif rest.startswith(r"\maketitle") or rest.startswith(r"\title{") or rest.startswith(r"\author{"):
            continue
        else:
            out.append(("para", rest))
    return out


if __name__ == "__main__":
    for i, (k, v) in enumerate(walk()):
        print(f"{i:2d} {k[:44]:46s} {v[:60]!r}")
