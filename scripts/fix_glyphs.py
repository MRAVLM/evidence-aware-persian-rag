"""Replace characters that the Persian face (B Nazanin) has no glyph for.

B Nazanin's character map has no U+0654 (combining hamza above), so every ezafe written as
"هٔ" (heh + hamza) would print as an empty box.  The same font maps U+06C0 (heh with yeh above,
"ۀ") to a heh-with-mark glyph, which is the form Persian typesetting uses for exactly this ezafe.
Em and en dashes are missing too; they are set in the Latin face.

    python revised/scripts/fix_glyphs.py
"""
from __future__ import annotations

from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "fa_content.tex"

HEH = "\u0647"
HAMZA = "\u0654"
HEH_YEH = "\u06c0"

DASHES = {"\u2014": r"\textenglish{---}", "\u2013": r"\textenglish{--}"}


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    before = (text.count(HAMZA), sum(text.count(d) for d in DASHES))
    text = text.replace(HEH + HAMZA, HEH_YEH)
    text = text.replace(HAMZA, "")
    for old, new in DASHES.items():
        text = text.replace(old, new)
    SRC.write_text(text, encoding="utf-8")
    print("hamza/dash occurrences before:", before)
    print("left: hamza", text.count(HAMZA), "em", text.count("\u2014"), "en", text.count("\u2013"))


if __name__ == "__main__":
    main()
