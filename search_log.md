# گزارش جست‌وجوی منابع (مرحله ۳ / پ-۱ و پ-۲)

تاریخ جست‌وجو: ۲۰۲۶-۱۲-۰۴ (۴ دسامبر ۲۰۲۶).

## چه چیزی جست‌وجو شد

جست‌وجوی وب با پرسش‌های زیر (موتور جست‌وجوی عمومی، بدون پروتکل مرور نظام‌مند):

- Persian retrieval-augmented generation abstention
- evidence sufficiency benchmark answer abstention RAG
- Persian RAG BGE-M3 Wikipedia corpus evaluation
- selective prediction / abstention in RAG (risk–coverage)

سپس مشخصات هر منبع نامزد از صفحهٔ اصلی ناشر یا arXiv خوانده شد (نه از حافظه و نه از خلاصهٔ موتور جست‌وجو).

## نتیجه

1. **کار نزدیک فارسی یافت شد**: سامانهٔ RAG فارسی (arXiv:2411.02832). این یافته ادعای «نخستین مطالعهٔ کنترل‌شده» را تضعیف کرد؛ در نتیجه ادعای نوآوری از مقاله حذف و با توصیف دامنه جایگزین شد (بند ۱۱ در `changelog.md`).
2. **کار نزدیک دربارهٔ کفایت شواهد یافت شد**: محک کفایت شواهد برای کالیبراسیون خودداری در RAG، *Computers, Materials & Continua*، ۲۰۲۶.
3. منابع دیگر پیش‌نویس (Lewis 2020؛ Qwen2.5؛ BGE-M3؛ Dettmers 2023؛ Ji 2023؛ Darvish 2023؛ Khashabi 2021 و …) دست‌نخورده ماندند؛ هیچ‌کدام بازنویسی یا حذف نشد.

## منابع افزوده و مشخصات تأییدشده

| کلید | مشخصات | جایی که تأیید شد |
|---|---|---|
| `zhang2026sufficiency` | H. Zhang and W. Wu, “Do LLMs Know When Evidence is Insufficient? An Evidence Sufficiency Benchmark for Answer-Abstention Calibration in Retrieval-Augmented Generation,” *Computers, Materials & Continua*, vol. 89, no. 1, p. 69, 2026, DOI: 10.32604/cmc.2026.086343 | صفحهٔ ناشر (DOI)؛ عنوان/دوره/شماره/صفحه و DOI خوانده شد |
| `hosseini2024persianrag` | Hosseini et al., “PersianRAG: A Retrieval-Augmented Generation System for Persian Language,” arXiv:2411.02832, 2024 | صفحهٔ arXiv (شناسه، عنوان، سال) |

**نکتهٔ صداقت:** انتساب این مقاله به کنفرانس IKT 2024 در پرامپت آمده بود، اما در صفحهٔ arXiv چنین انتسابی دیده نشد؛ بنابراین در `refs.bib` به‌صورت arXiv ذکر شده و نه IKT. اگر داوری به نسخهٔ کنفرانسی نیاز دارد: **نیازمند ورودی کاربر: تأیید انتشار کنفرانسی مقالهٔ arXiv:2411.02832**.

## محدودیت این جست‌وجو (برای متن مقاله)

- جست‌وجوی نظام‌مند با بازهٔ زمانی، معیار ورود/خروج و پایگاه‌های ACL Anthology / IEEE Xplore / Google Scholar به‌صورت کامل انجام نشد؛ فقط جست‌وجوی وب عمومی و بررسی صفحهٔ اصلی منابع نامزد.
- بنابراین در مقاله هیچ عبارت «to our knowledge» یا «first» باقی نمانده است؛ ادعا به توصیف دامنه («we focus on…»، «we claim no absence of related work») محدود شده است.
- اگر نویسنده بخواهد ادعای «to the best of our search as of <date>» را برگرداند، باید همین جست‌وجو با تاریخ و پایگاه‌ها در مقاله ذکر شود؛ در وضعیت فعلی چنین ادعایی در متن نیست.
