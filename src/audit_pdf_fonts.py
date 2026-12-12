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
from pypdf import PdfReader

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

# Inspect font streams as well as rendered font names: a name alone does not
# establish embedding. Include form XObjects and Type0 descendant descriptors.
fonts = {}
visited = set()


def inspect_resources(resources):
    resources = resources.get_object()
    marker = id(resources)
    if marker in visited:
        return
    visited.add(marker)
    font_resources = resources.get("/Font")
    for ref in font_resources.get_object().values() if font_resources is not None else ():
        font = ref.get_object()
        key = (ref.idnum, ref.generation) if hasattr(ref, "idnum") else id(font)
        descendants = font.get("/DescendantFonts", [ref])
        embedded = True
        for child in descendants:
            descriptor = child.get_object().get("/FontDescriptor")
            descriptor = descriptor.get_object() if descriptor is not None else {}
            streams = [descriptor.get(k) for k in ("/FontFile", "/FontFile2", "/FontFile3")]
            embedded &= any(stream is not None and len(stream.get_object().get_data()) > 0 for stream in streams)
        fonts[key] = (str(font.get("/BaseFont", "unknown")), embedded)
    xobjects = resources.get("/XObject")
    if xobjects is not None:
        for ref in xobjects.get_object().values():
            obj = ref.get_object()
            if "/Resources" in obj:
                inspect_resources(obj["/Resources"])


reader = PdfReader(pdf)
for page in reader.pages:
    inspect_resources(page["/Resources"])
print("=== embedded font streams (pypdf resource walk) ===")
for name, embedded in fonts.values():
    print(f"{'PASS' if embedded else 'FAIL'}  {name} embedded={embedded}")
embedded_count = sum(embedded for _, embedded in fonts.values())
print(f"Embedded fonts: {embedded_count}/{len(fonts)}; pages: {len(reader.pages)}")
raise SystemExit(0 if fonts and embedded_count == len(fonts) else 1)
