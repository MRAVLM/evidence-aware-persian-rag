"""Insert the new protocol paragraph into fa_content.tex and shift the later blocks by one.

The English manuscript gained one paragraph (the clarified C protocol, block 36), so every Persian
block from 36 onwards must move up by one, and block 36 holds the translation of the new paragraph.
Block 35 is rewritten to hold only the retrieval/split sentences, so nothing is duplicated.

    python revised/scripts/renumber_fa.py
"""
from __future__ import annotations

import re
from pathlib import Path

REV = Path(__file__).resolve().parents[1]
SRC = REV / "fa_content.tex"

BLOCK35 = (
    "بازیابی یک بار برای هر تقسیم محاسبه و مشترک می‌شود، پس تفاوت‌ها نمی‌توانند از بازیاب بیایند، "
    "و کالیبراسیون، وزن‌ها و $\\tau$ پس از تنظیم روی توسعه منجمد و هرگز روی آزمون بازتنظیم نمی‌شوند. "
    "seedهای 1، 2 و 3 هر یک برای همهٔ 180 پرسش آزمونِ A و B پاسخ تولید کردند و هر پاسخ قضاوت شد، "
    "بنابراین اعدادشان میانگین سه تولید مستقل است و هر تفاوت در هر seed جداگانه بررسی شده است."
)

BLOCK36 = (
    "C سومین اجرا از این نوع نیست و آن را چنین توصیف نمی‌کنیم. دروازهٔ آن قطعی است: همان 180 امتیاز "
    "زیر هر seed همان تصمیم‌ها را می‌دهد، پس سه اجرایش به‌حکم ساخت یکی است. وقتی دروازه پرسشی را "
    "می‌پذیرد، C چیز تازه‌ای تولید نمی‌کند — پاسخ A را برای همان seed بازاستفاده می‌کند، که در هر مورد "
    "با کلید \\textenglish{generation\\_reused\\_from} ثبت شده است، و همهٔ 234 پاسخ پذیرفته‌شده "
    "بایت‌به‌بایت با A یکی هستند. بنابراین سطرهای C یک گذر قطعی از دروازه روی سه اجرای A است و "
    "تغییرپذیری seed که به ارث می‌برد از A است. خود امتیازها بازپخش شده‌اند نه بازمحاسبه، چون "
    "چک‌پوینت 2.3 گیگابایتی BGE-M3 برای تعبیهٔ دوبارهٔ پیکره قابل دانلود نبود: بازپخش همهٔ 180 مقدار "
    "آرشیوی را بازتولید می‌کند و در پیش‌بینی‌های منتشرشده با نشان \\textenglish{replayed} مشخص است، "
    "و بازمحاسبهٔ پوشش از متن قطعه‌ها و امتیازهای بازیابی مقادیر ذخیره‌شده را تا $1.5\\times10^{-4}$ "
    "بازتولید می‌کند، همان گِردکردن فایل‌های منتشرشده."
)


def main() -> None:
    raw = SRC.read_text(encoding="utf-8")
    head, *rest = re.split(r"(?m)^%%B\s+(\w+)\s*$", raw)
    pairs: list[tuple[str, str]] = []
    for i in range(0, len(rest) - 1, 2):
        pairs.append((rest[i], rest[i + 1]))

    shifted: list[tuple[str, str]] = []
    inserted = False
    for key, body in pairs:
        if key.isdigit() and int(key) >= 36:
            key = str(int(key) + 1)
        if not inserted and key.isdigit() and int(key) > 36 and int(key) <= 37:
            # the new block 36 goes immediately before the (shifted) old block 36
            shifted.append(("36", "\r\n" + BLOCK36 + "\r\n%%E\r\n"))
            inserted = True
        shifted.append((key, body))

    out = [head]
    for key, body in shifted:
        if key == "35":
            body = "\r\n" + BLOCK35 + "\r\n%%E\r\n"
        out.append(f"%%B {key}\r\n{body.lstrip(chr(13)).lstrip(chr(10))}")
    SRC.write_text("".join(out), encoding="utf-8")
    print("blocks now:", [k for k, _ in shifted])


if __name__ == "__main__":
    main()
