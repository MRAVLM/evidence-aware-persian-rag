"""Persian text utilities shared by the evidence gate, BM25 and the evaluation code.

Everything here is deterministic and rule based so that every score can be explained:
normalisation maps Arabic/Persian character variants onto one form, converts Persian and
Arabic digits to ASCII digits, and turns ZWNJ (نیم‌فاصله) into a space.
"""
from __future__ import annotations

import re
import unicodedata

_CHAR_MAP = str.maketrans({
    "ي": "ی", "ى": "ی", "ك": "ک", "ۀ": "ه", "ة": "ه", "ؤ": "و", "إ": "ا", "أ": "ا", "آ": "ا", "ٱ": "ا",
    "۰": "0", "۱": "1", "۲": "2", "۳": "3", "۴": "4", "۵": "5", "۶": "6", "۷": "7", "۸": "8", "۹": "9",
    "٠": "0", "١": "1", "٢": "2", "٣": "3", "٤": "4", "٥": "5", "٦": "6", "٧": "7", "٨": "8", "٩": "9",
    "\u200c": " ", "\u200d": " ", "\u200e": "", "\u200f": "", "\u0640": "", "\u00a0": " ",
})
_DIACRITICS = re.compile(r"[\u064b-\u065f\u0670\u06d6-\u06ed]")
# keep only ASCII letters/digits and the Persian letter block (Arabic punctuation ، ؟ ؛ is dropped)
_NON_WORD = re.compile(r"[^0-9a-z\u0620-\u064a\u0660-\u0669\u067e\u0686\u0698\u06a9\u06af\u06cc]+")

# Closed-class function words that carry no topical information for term coverage / BM25.
# One lexical class per line; written as an explicit tuple so the list is auditable.
STOPWORDS = set(
    "از تا به در با برای بدون درباره روی درون میان بین ضمن طی بر طبق نسبت همراه علی رغم پس قبل بعد زیر بالا "
    "را رو های ها ترین می بی هیچ یک همه چندین بسیاری چند بسیار کم بیشتر بیش کمتر کمترین بیشترین "
    "و یا اما ولی لکن اگر مگر که چون زیرا آنکه تا اینکه "
    "چرا چگونه چیست کیست کدام کدامند کجاست چندم چه چقدر کجا کی کسی چیزی آیا "
    "است هستند بود بودن بودند باشد بودیم بودید هست هستم هستید هستیم نیست نیستند نبود نبودند "
    "نشود شود شد نشد شدم شدن خواهد داشت داریم دارید دارد داشتم داشتن نداشت ندارند بوده "
    "خود خودش خودشان خودم خودتان شما ما آن این آنها ایشان او وی من "
    "هم نیز حتی مانند مثل همچنان همچو تنها فقط کلی تمام بشکل عنوان "
    "باش باشه شده کرده کردند کرد می‌کند می‌کنند می‌کرد می‌کردند نمی نمی‌تواند نمی‌توانند نمی‌شود می‌شود می‌باشد "
    "توان تواند توانند باید شاید احتمالاً می‌تواند می‌توان می‌توانند "
    "دیگری دیگر دیگران برخی بعضی هر هرچه جزء قسم "
    "the a an of in on and or to is are what which who when where how"
    .replace("\u200c", " ").split()
)

def normalize(text: str) -> str:
    """Lower-case, fold character variants and digits, drop diacritics, collapse spaces."""
    text = unicodedata.normalize("NFC", text).translate(_CHAR_MAP)
    text = _DIACRITICS.sub("", text)
    text = text.lower()
    text = _NON_WORD.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip()


def tokenize(text: str) -> list[str]:
    return normalize(text).split()


def content_tokens(text: str, min_len: int = 3) -> list[str]:
    """Lower-cased content tokens: function words and tokens shorter than `min_len` removed."""
    return [t for t in tokenize(text) if len(t) >= min_len and t not in STOPWORDS]


def _matches(term: str, token: str, prefix_len: int = 5, max_suffix: int = 3) -> bool:
    """Verbatim match, or a stem-tolerant match: the shorter form is a prefix of the longer one
    (inflectional suffix such as ی، ها، ن), or both share a `prefix_len` stem."""
    if term == token:
        return True
    short, long = sorted((term, token), key=len)
    if len(short) >= 3 and len(long) - len(short) <= max_suffix and long.startswith(short):
        return True
    return len(term) >= prefix_len and len(token) >= prefix_len and term[:prefix_len] == token[:prefix_len]


def term_coverage(question: str, evidence: str, min_len: int = 3, prefix_len: int = 5) -> tuple[float, list[str]]:
    """Fraction of question content tokens that occur in the evidence text (see `_matches`).

    Returns (coverage, missing_tokens); the missing tokens are what the evidence does not talk about.
    """
    q_terms = sorted(set(content_tokens(question, min_len)))
    if not q_terms:
        return 1.0, []
    ev_tokens = [t for t in set(tokenize(evidence)) if len(t) >= min_len]
    covered, missing = 0, []
    for term in q_terms:
        if any(_matches(term, t, prefix_len) for t in ev_tokens):
            covered += 1
        else:
            missing.append(term)
    return covered / len(q_terms), missing
