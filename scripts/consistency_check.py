"""Compare the numeric content of the three versions of the paper.

The English version is the reference. Persian/Arabic-Indic digits and the Persian decimal and
thousands separators are normalised to the Latin forms first, so a difference in script is not
reported as a difference in value. LaTeX comments are stripped; the bibliography is excluded
because the published titles carry their own years and volume numbers.
"""
from __future__ import annotations

import collections
import re
from pathlib import Path

REV = Path(__file__).resolve().parents[1]
FA_DIGITS = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')
SEP = {'٫': '.', '٬': ''}

CMD_ARG = re.compile(r'\\(cite|ref|label|includegraphics|begin|end|bibliography|bibliographystyle)(\[[^\]]*\])?\{[^{}]*\}')
NUM = re.compile(r'\d+(?:\.\d+)?')


def load(name: str) -> str:
    text = (REV / name).read_text(encoding='utf-8')
    text = text.split('\\begin{document}', 1)[-1]        # body only: page geometry is not content
    text = re.sub(r'(?m)(?<!\\)%.*$', '', text)          # comments
    text = re.sub(r'\\begin\{thebibliography\}.*?\\end\{thebibliography\}', '', text, flags=re.S)
    text = CMD_ARG.sub(' ', text)
    return text


def numbers(text: str) -> collections.Counter:
    for k, v in SEP.items():
        text = text.replace(k, v)
    text = text.translate(FA_DIGITS)
    return collections.Counter(NUM.findall(text))


def main() -> None:
    en = numbers(load('paper_en.tex'))
    fa = numbers(load('paper_fa.tex'))
    bi = numbers(load('paper_bilingual.tex'))
    print(f'distinct numbers: en={len(en)} fa={len(fa)} bilingual={len(bi)}')
    # the bilingual document prints every paragraph twice, so only the set of values is comparable
    for label, other in (('fa', fa), ('bilingual', bi)):
        missing = sorted(set(en) - set(other), key=float)
        extra = sorted(set(other) - set(en), key=float)
        print(f'{label}: {len(missing)} value(s) missing, {len(extra)} extra', missing, extra)
    print()
    for label, other in (('fa', fa), ('bilingual', bi)):
        only_en = en - other
        only_other = other - en
        print(f'\n== {label} vs en: {sum(only_en.values())} number(s) only in en, '
              f'{sum(only_other.values())} only in {label}')
        if only_en:
            print('  only in en :', dict(sorted(only_en.items())[:40]))
        if only_other:
            print(f'  only in {label}:', dict(sorted(only_other.items())[:40]))


if __name__ == '__main__':
    main()
