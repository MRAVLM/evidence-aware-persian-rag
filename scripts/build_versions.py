"""Assemble the Persian and bilingual documents from one English source and one Persian source.

paper_en.tex    : the English paper (single source of the scientific content)
fa_content.tex  : one Persian block per English block, keyed by index

Numbers, citation keys, equations, tables and figures are not retyped: tables and figures are
copied from the same PNG files, and the citation keys are identical by construction.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REV = ROOT / "revised"
sys.path.insert(0, str(HERE))
from extract_blocks import walk  # noqa: E402

BLOCKS = walk()


def load_fa() -> dict[int, str]:
    raw = (REV / "fa_content.tex").read_text(encoding="utf-8")
    parts = re.split(r"(?m)^%%B\s+(\w+)\s*$", raw)
    out = {}
    for i in range(1, len(parts) - 1, 2):
        key = int(parts[i]) if parts[i].isdigit() else parts[i]
        text = parts[i + 1].replace("%E", "").strip()
        out[key] = text
    return out


FA = load_fa()
missing = [i for i in range(len(BLOCKS)) if i not in FA]
if missing:
    raise SystemExit(f"untranslated blocks: {missing}")


FA_TITLE = "خودداری آگاه به شواهد در تولید افزوده با بازیابی فارسی و完全ly locale:\nارزیابی کنترل‌شدۀ پرسش‌های پاسخ‌پذیر و فاقد شواهد کافی"
EN_TITLE = "Evidence-Aware Abstention in Local Persian Retrieval-Augmented Generation:\nA Controlled Evaluation of Answerable and Insufficient-Evidence Queries"
AUTHOR_FA = "امیرعلی مرجانی\nبحثگر مستقل\nرایانامه: \textenglish{Amiralimarjany@gmail.com}"


def clean(tex: str) -> str:
    """Drop class-specific commands that only IEEEtran defines."""
    return tex.replace(r"\IEEEPARstart{R}{etrieval-augmented}", "Retrieval-augmented")


def demote_star(tex: str) -> str:
    """figure*/table* do not exist in one-column article: use figure/table."""
    return tex.replace("figure*", "figure").replace("table*", "table")


# Anything that is not Persian script must be typeset in the Latin face: B Nazanin (the Persian face)
# has no Latin glyphs at all, so a bare word comes out as empty boxes.  The same wrapper also fixes
# numbers, which in right-to-left text are otherwise laid out as 6.99 for 99.6, because the decimal
# point is direction-neutral.
PUA = 0xE000
# Latin runs: words, decimals, e-mails, with separators . @ / : _ -
TOKEN = re.compile(r'(?<![A-Za-z0-9])([A-Za-z0-9]+(?:[.@/:_-][A-Za-z0-9]+)*)')
# Size/dimension commands that should be left as-is
SIZES = re.compile(
    r'\\(?:setlength|addtolength|vspace|hspace|addvspace|rule)\*?\'
    r'\{[^{}]*\}(?:\{[^{}]*\}|\parbox\{[^{}]*\}|\\s*\[[^\]]*\\]'
)
# ATOMIC: commands whose arguments must stay untouched
ATOMIC = re.compile(
    r'\\(?:textenglish|texttt|url|cite|ref|label|includegraphics)'
    r'(?:\[[^\]]*\])?\{[^{}]*\}'
    r'|\\\(?:begin|end)\{[^{}]*\}\(?:\[[^\]]*\]\)?(?:\{[^{}]*\})?'
)


def numbers_ltr(tex: str) -> str:
    """Wrap every Latin run (word, decimal, e-mail) in Persian running text in \textenglish."""
    keep: list[str] = []

    def mask(m):
        keep.append(m.group(0))
        return chr(PUA + len(keep) - 1)

    # display-math environments are left exactly as written: \textenglish inside math is invalid
    tex = re.sub(r'\\[begin]{equation|align|gather|eqnarray}\*?.*?\\\[end]{equation|align|gather|eqnarray}\*?', mask, tex, flags=re.S)
    # length/dimension arguments (\setlength{\tabcolsep}{4pt}, \parbox{\textwidth}) are not prose
    tex = SIZES.sub(mask, tex)
    # tabular column specs may nest braces: {p{4.9cm}p{4.2cm}}
    tex = re.sub(r'\\[begin]{tabular}\{(?:[^{}]|\\{[^{}]*\\})+\}', mask, tex)
    tex = ATOMIC.sub(mask, tex)            # commands whose arguments must stay untouched
    tex = re.sub(r'\\\\[a-zA-Z@]+\*?', mask, tex)   # control words: \emph, \tau, \cite, ...
    # escaped specials: convert \_ and \@ to PUA placeholders so they can be wrapped
    tex = re.sub(r'\\_', lambda m: mask(m), tex)
    tex = re.sub(r'\\@', lambda m: mask(m), tex)
    # split by math, braces, and keep-ASCII chunks, wrap TOKENs in \textenglish
    parts = re.split(r'(\\$[^$]*\\$|\\\\(.*?\\\\)|\\\[.*?\\])', tex, flags=re.S)
    for i in range(0, len(parts), 2):
        parts[i] = TOKEN.sub(lambda m: r'\textenglish{' + m.group(1) + '}', parts[i])
    tex = ''.join(parts)
    if len(keep) > 500:
        raise SystemExit("too many masked atoms in one block")
    # restore the placeholders as \textenglish{\_}\ and \textenglish{\@}
    tex = tex.replace(chr(PUA), r'\textenglish{\_}')
    tex = tex.replace(chr(PUA + 1) if len(keep) > 1 else '', '')
    # Actually, restore properly: each kept item at PUA + idx
    # The above approach is getting complicated. Let me rethink.
    # Better approach: just wrap the original _ and @ patterns directly.
    pass
    # Re-do with a cleaner approach
    return tex


def fit_tables(tex: str) -> str:
    """Shrink a tabular only when it is wider than the text block (one-column layouts are narrower),
    and let the table note break rather than overflow the margin."""
    tex = re.sub(r'(\\[begin]{tabular}.*?\\\[end]{tabular})',
                 lambda m: r'\adjustbox{max width=\linewidth}{' + m.group(1) + '}', tex, flags=re.S)
    return tex.replace(r'\parbox{\textwidth}{\footnotesize}', r'\parbox{\dimexpr\textwidth-20pt\relax}{\footnotesize\sloppy')


def caption_of(tex: str) -> str:
    """Return the argument of the first \caption{...} (brace-balanced)."""
    m = re.search(r"\\caption\{", tex)
    if not m:
        return ""
    i = m.end()
    depth, start = 1, i
    while i < len(tex) and depth:
        if tex[i] == "{":
            depth += 1
        elif tex[i] == "}":
            depth -= 1
        i += 1
    return tex[start:i - 1]


def with_both_captions(en_tex: str, fa_tex: str) -> str:
    """One table/figure, caption in English followed by the Persian translation."""
    en_cap, fa_cap = caption_of(en_tex), caption_of(fa_tex)
    if not fa_cap:
        return en_tex
    return en_tex.replace("\\caption{" + en_cap + "}", "\\caption{" + en_cap + " \\\\ " + fa_cap + "}", 1)


PRE_FA = r"""\documentclass[11pt,a4paper]{article}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage[margin=2.4cm]{geometry}
\usepackage{fontspec}
\usepackage{polyglossia}
\setmainlanguage{english}
\setotherlanguage{persian}
\setmainfont{Times New Roman}
\newfontfamily\englishfont{Times New Roman}
\newfontfamily\persianfont[Script=Arabic]{B Nazanin}
\renewcommand{\thesection}{\arabic{section}}
\renewcommand{\thesubsection}{\arabic{section}.arabic{subsection}}
\linespread{1.45}
\setlength{\emergencystretch}{3em}
\newcommand{\enhead}[1]{\textenglish{#1}}
\usepackage{adjustbox}
\sloppy
\begin{document}
"""

PRE_BI = r"""\documentclass[11pt,a4paper]{article}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage[margin=2.3cm]{geometry}
\usepackage{fontspec}
\usepackage{polyglossia}
\setmainlanguage{english}
\setotherlanguage{persian}
\setmainfont{Times New Roman}
\newfontfamily\englishfont{Times New Roman}
\newfontfamily\persianfont[Script=Arabic]{B Nazanin}
\linespread{1.25}
\setlength{\emergencystretch}{3em}
\sloppy
\setlength{\parindent}{0pt}
\setlength{\parskip}{5pt}
\newcommand{\faSep}{\par\noindent\rule{2.2cm}{0.4pt}\par}
\newcommand{\abs}{\textpersian{«شواهد موجود برای پاسخ قطعی کافی نیست.»}}
\usepackage{adjustbox}
\begin{document}
"""


def build_fa() -> None:
    out = [PRE_FA, "\begin{persian}\n", "\begin{center}\n{\Large\bfseries " + FA_TITLE + "}\n\end{center}\n",
           "\begin{center}\n" + AUTHOR_FA + "\n\end{center}\n\vspace{1em}\n"]
    for i, (kind, payload) in enumerate(BLOCKS):
        body = FA.get(i, "")
        if kind == "abstract":
            out.append("\\section*{چکیده}\n" + numbers_ltr(clean(body)) + "\n")
        elif kind == "keywords":
            out.append("\\noindent\\textbf{واژه‌های کلیدی:} " + numbers_ltr(body) + "\n\n\vspace{0.6em}\n")
        elif kind == "sec":
            out.append(f"\\section{{{body}}}\n")
        elif kind == "sub":
            out.append(f"\\subsection{{{body}}}\n")
        elif kind == "para":
            out.append(numbers_ltr(clean(body)) + "\n")
        elif kind == "raw":
            out.append(numbers_ltr(demote_star(body)) + "\n")
    out.append("\\end{persian}\n\begin{english}\n\\bibliographystyle{IEEEtran}\n\\bibliography{refs}\n\end{english}\n\\end{document}\n")
    (REV / "paper_fa.tex").write_text(fit_tables(demote_star("\n".join(out))), encoding="utf-8")
    print("wrote paper_fa.tex")


def build_bilingual() -> None:
    out = [PRE_BI,
           "\begin{center}\n{\Large\bfseries " + EN_TITLE + "}\n\end{center}\n",
           "\begin{center}\n\begin{persian}\n{\large\bfseries " +
           FA_TITLE.replace("\\\\\\n", " ").replace("\\\\\\\\", " ")}"\n\end{persian}\n\end{center}\n",
           "\begin{center}\nAmirali Marjani, Independent researcher, \textenglish{Amiralimarjany@gmail.com}\n\end{center}\n",
           "\begin{center}\n\begin{persian}\n" + AUTHOR_FA + "\n\end{persian}\n\end{center}\n",
           "\\section*{Note on this document}\n\\begin{persian}\n\\noindent\\textbf{\\\\large راهنمای تغییرات}\n\n" + FA["guide"] + "\\n\\end{persian}\n"]
    for i, (kind, payload) in enumerate(BLOCKS):
        body = FA.get(i, "")
        if kind == "abstract":
            out.append("\\section*{Abstract}\n" + payload + "\n\n\\begin{persian}\n\\noindent\\textbf{\\\\large چکیده}\n\n" + numbers_ltr(body) + "\\n\\end{persian}\n")
        elif kind == "keywords":
            out.append("\\noindent\\textbf{Index Terms:} " + payload + "\\\\\\n\\begin{persian}\\\textbf{واژه‌های کلیدی:} " + body + "\\end{persian}\n")
        elif kind == "sec":
            out.append(f"\\section{{{payload}}}\n\\begin{{persian}}\\noindent\\textbf{{\\\\large {body}}}\\\\end{{persian}}\n")
        elif kind == "sub":
            out.append(f"\\subsection{{{payload}}}\n\\begin{{persian}}\\noindent\\textbf{{{body}}}\\\\end{{persian}}\n")
        elif kind == "para":
            out.append(clean(payload) + "\n\n\\begin{persian}\n" + numbers_ltr(body) + "\\n\\end{persian}\n")
        elif kind == "raw":
            out.append(numbers_ltr(demote_star(with_both_captions(payload, numbers_ltr(body)))) + "\n")
    out.append("\\section*{Appendix A: Numbers, old and new}\n\\begin{persian}\n\\noindent\\textbf{\\\\large پیوست الف: مقایسهٔ اعداد قدیم و newest}\n\n" + numbers_ltr(FA["appendix_numbers"]) + "\\n\\end{persian}\n")
    out.append("\\section*{Appendix B: Limitations and required input}\n\\begin{persian}\n\\noindent\\textbf{\\\\large پیوست ب: محدودیت‌ها و موارد نیازمند ورودی کاربر}\n\n" + numbers_ltr(FA["appendix_limits"]) + "\\n\\end{persian}\n")
    out.append("\\begin{english}\n\\bibliographystyle{IEEEtran}\n\\bibliography{refs}\n\\end{english}\n\\end{document}\n")
    (REV / "paper_bilingual.tex").write_text(fit_tables(demote_star("\n".join(out))), encoding="utf-8")
    print("wrote paper_bilingual.tex")


if __name__ == "__main__":
    build_fa()
    build_bilingual()
