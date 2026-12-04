from pathlib import Path

ZWNJ = "\u200c"
WORD = "می" + ZWNJ + "شود"          # mi-shavad, ezafe-free ZWNJ word
WORD2 = "کتاب" + ZWNJ + "ها"

lines = [
    r"\documentclass[14pt]{article}",
    r"\usepackage{fontspec}",
    r"\newfontfamily\faB[Script=Arabic]{Tahoma}",
    r"\newfontfamily\faN[Script=Arabic]{B Nazanin}",
    r"\begin{document}",
    r"{\faB ref: " + WORD + " " + WORD2 + "}",
    r"\par{\faN zwnj: " + WORD + " " + WORD2 + "}",
    r"\par{\faN kern: می\kern0pt{}شود کتاب\kern0pt{}ها}",
    r"\par{\faN hsp: می\hspace{0pt}شود کتاب\hspace{0pt}ها}",
    r"\end{document}",
]
Path("probe_zwnj.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("wrote probe_zwnj.tex")
