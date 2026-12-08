"""Independent per-page font audit of the built PDF.

Uses pdfminer.six (not the LaTeX log) to report, for every page, which fonts
actually draw ink, at which sizes, and how many characters each one renders, so
the claim "the body is Times" is checked on the artifact rather than on the build.

    python scripts/audit_pdf_fonts.py [pdf]
"""
from __future__ import annotations

import sys
from collections import defaultdict

from pdfminer.high_level import extract_pages
from pdfminer.layout import LTChar, LTTextContainer

pdf = sys.argv[1] if len(sys.argv) > 1 else "paper_en_ieee.pdf"

total: dict[str, int] = defaultdict(int)
for pageno, layout in enumerate(extract_pages(pdf), start=1):
    chars: dict[str, list] = defaultdict(list)
    sample: dict[str, str] = {}
    for element in layout:
        if not isinstance(element, LTTextContainer):
            continue
        for line in element:
            if not hasattr(line, "__iter__"):
                continue
            for ch in line:
                if not isinstance(ch, LTChar):
                    continue
                name = ch.fontname
                chars[name].append(round(ch.size, 1))
                total[name] += 1
                sample.setdefault(name, "")
                if len(sample[name]) < 40 and ch.get_text().strip():
                    sample[name] += ch.get_text()
    print(f"--- page {pageno} ---")
    for name, sizes in sorted(chars.items(), key=lambda kv: -len(kv[1])):
        common = sorted({s for s in sizes}, key=lambda s: -sizes.count(s))[:4]
        print(f"  {len(sizes):6d} chars  {name:38s} sizes {common}  e.g. {sample[name][:38]!a}")

print("=== totals over the document ===")
for name, n in sorted(total.items(), key=lambda kv: -kv[1]):
    print(f"  {n:7d}  {name}")
body = sum(n for k, n in total.items() if "Termes" in k)
print(f"Total characters: {sum(total.values())}; TeX Gyre Termes (Times): {body} "
      f"({100.0 * body / max(1, sum(total.values())):.1f}%)")
