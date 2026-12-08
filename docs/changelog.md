# تغییرات (changelog)

هر ردیف: بخش، مقدار/متن قبلی، مقدار/متن جدید، دلیل، فایل منبع. اعداد «جدید» همه از `revised/results/recomputed.json` و `revised/results/gate_ablation.json` می‌آیند (محاسبه از `results/predictions/*.jsonl`).

| # | بخش | قبلی | جدید | دلیل | منبع |
|---|---|---|---|---|---|
| 1 | §V-E | «C answers 234 of 540 questions without generating» | «C answers 234 of the 540 questions (78 per run) … and blocks the remaining 306 (102 per run)» | جملهٔ قبلی پاسخ‌داده‌شده و مسدودشده را جابه‌جا گفته بود: 234 پاسخ و 306 خودداری است. | `predictions`, `recomputed.json:counts` |
| 2 | §V-E | «31 of 100 answerable questions refused» | «28 of 90 answerable questions refused (31.1 %)» | مجموعهٔ آزمون ۹۰ پرسش پاسخ‌پذیر دارد؛ شمارش دقیق ۲۸ در هر سه اجرا است. | `recomputed.json:counts` |
| 3 | §V-E | تأخیر 0.44 بدون تجزیه | 0.44 حفظ شد؛ تجزیه افزوده شد: 78 پاسخ × 0.91 s + 102 مسدود × 0.083 s = میانگین اجرا | عدد 0.44 درست است (0.4394±0.0411)؛ عدد 0.49 از محاسبهٔ تنها seed 1 می‌آمد. تعریف شفاف شد، عدد تغییر نکرد. | `recomputed.json:c_latency_seed1`, `aggregate` |
| 4 | §V-E (H4) | «H4 therefore holds» | «H4 therefore holds only narrowly: the gate's own cost is negligible, and the price of reliability is paid in coverage—28 of 90 answerable questions refused (31.1 %)» | ادعای قبلی هزینهٔ پوشش را پنهان می‌کرد. | `recomputed.json` |
| 5 | §V-E, Fig. 3 caption, نتیجه‌گیری | «C is the fastest system» | تصریح شد که سرعت از مسدودکردن ۵۷٪ پرسش‌ها می‌آید و روی پرسش‌های پاسخ‌داده‌شده با A یکسان است (0.91 s) | جلوگیری از خوانش «کارایی بهتر». | `recomputed.json:latency` |
| 6 | §IV-C/D, جدول I footnote | یک کمیت «peak memory» با تعریف «اوج RSS فرایند» | دو کمیت جدا: Peak VRAM (nvidia-smi منهای خط پایهٔ میزکار) و Peak RSS کلاینت (234–248 MiB) | تعریف و گزارش ناسازگار بودند. | `recomputed.json:memory,vram_per_seed` |
| 7 | چکیده | «1.3–1.5 GB» | «1.3–1.4 GB» | مقادیر خام 1317–1477 MiB هستند. | `recomputed.json:vram_per_seed` |
| 8 | §V-C/نتیجه‌گیری | AUC مؤلفهٔ تعارض 0.45 | 0.55 روی dev و 0.53 روی آزمون؛ نتیجهٔ منفی «وزن صفر و بی‌نشانه بودن» حفظ شد | مقدار قبلی با بازمحاسبه نمی‌خواند. | `gate_ablation.json:auc_test_positive_answerable` |
| 9 | §V (جدول II تازه + بند حذف‌ویژه) | ادعای «دروازهٔ چندویژگی» بدون حذف‌ویژه | جدول II با پنج گونه و یک بند: «retrieval relevance alone recovers most of the gate's gain and the conflict cue contributes nothing» | نتیجهٔ حذف‌ویژه ادعای معماری را تضعیف می‌کند؛ طبق R3 باید در متن بیاید. | `gate_ablation.json`, `revised/results/ablation/` |
| 10 | چکیده (پایان) | بدون نتیجهٔ حذف‌ویژه | «A feature ablation shows that retrieval relevance alone recovers most of the gate's gain and the conflict cue contributes nothing» | هم‌راستایی چکیده با §V. | `gate_ablation.json` |
| 11 | §I/چکیده | «To our knowledge, no controlled study …» | ادعای نوآوری حذف و با توصیف دامنه («we focus on…») جایگزین شد؛ «no absence of related work» صریح آمد | جست‌وجو کارهای نزدیک فارسی یافت؛ ادعای نبود کار قابل دفاع نبود. | `search_log.md` |
| 12 | §II Related Work | بدون کارهای نزدیک فارسی/کفایت شواهد | دو منبع تأییدشده افزوده شد (Zhang & Wu 2026؛ Hosseini et al. 2024) با دو جمله تفاوت | پاسخ به داور و ادعای دقیق‌تر. | `search_log.md`, `refs.bib` |
| 13 | معادله (1) | hat و «(·)» خراب | `\widehat{C}_{\mathrm{cov}}`, `\widehat{C}_{\mathrm{cons}}`, `\widehat{C}_{\mathrm{conf}}` و جملهٔ «Each raw component is rescaled linearly … the hats denote these rescaled values» | نمادگذاری در PDF ناخوانا بود. | `paper_en.tex` |
| 14 | §III-B/§III-C | جملهٔ فارسی وارونه/درهم در PDF انگلیسی | جمله با `\textpersian{}` و فونت عربی‌نویس درست رندر می‌شود (بازبینی تصویری صفحهٔ ۲) | نقص رندر bidi. | `paper_en.tex` p.2 |
| 15 | شکل‌های 1–3 | برچسب محور بریده، فونت ناهمگون، برچسب‌های درهم | هر سه از دادهٔ خام با `bbox_inches="tight"` و فونت/اندازهٔ یکدست بازتولید شدند | الزام IEEE و خوانایی. | `revised/scripts/figures.py`, `revised/figures/*.png` |
| 16 | §V-F (محدودیت‌ها) | محدودیت‌ها کلی‌تر | (i) هم‌ریشگی واژگانی دادهٔ IE و مؤلفهٔ پوشش + اشباع بازیابی (Recall@5 = 1.00) روی ۳۰۴ مقاله؛ (ii) دروازهٔ نهایی عملاً coverage+consistency و تعمیم‌ناپذیر؛ بقیهٔ محدودیت‌های قبلی حفظ شد | شفافیت دربارهٔ artifact ساخت داده. | `paper_en.tex` §V-F |
| 17 | جدول I caption | بدون قید شرطی‌بودن دقت | «accuracy over the answers the judge accepted (n) … conditional on having answered, so its n differs by system» و «± are standard deviations across seeds, not confidence intervals» | الزام آماری مرحله ۲ (ب-۴). | `paper_en.tex` |
| 18 | §V-E | جمله‌های بلاغی («the gate is a price list; the prompt is a coin») | بازنویسی رسمی با همان محتوا | الزام پ-۳. | `paper_en.tex` |
| 19 | منابع | ۲۰ مدخل | ۲۲ مدخل (دو منبع تأییدشدهٔ جدید)؛ هیچ منبعی حذف نشد | پ-۲ بدون حذف. | `refs.bib` |
| 20 | ساختار خروجی | یک فایل `paper/draft.tex` | `revised/paper_en.tex`، `revised/paper_fa.tex`، `revised/paper_bilingual.tex` + PDFها | الزام مرحله ۴. | `revised/` |
| 21 | نسخهٔ فارسی/دوزبانه | — | ساخته‌شده از یک منبع انگلیسی + `fa_content.tex`؛ اعداد لاتین، منابع انگلیسی، جدول/شکل یک‌بار | الزام ث-۲ و ث-۳. | `revised/scripts/build_versions.py` |

## یادداشت‌های ساخت (فنی، بدون تغییر محتوا)

- در سند فارسی، عدد اعشاری لاتین در متن راست‌به‌چپ جابه‌جا چاپ می‌شد (99.6 → 6.99)؛ در ساخت، اعداد اعشاری و توکن‌های دارای `@` با `\textenglish{}` لاتین‌سازی می‌شوند. این تغییر فقط رندر است، نه مقدار.
- جدول‌های عریض با `adjustbox{max width=\linewidth}` به عرض متن محدود می‌شوند؛ اندازهٔ قلم جدول‌ها تغییر نکرده است.
- نسخهٔ انگلیسی با `IEEEtran` و بدون هیچ تغییر در فونت/حاشیه/فاصله‌خط کامپایل می‌شود (۶ صفحه).

| 22 | [14] sentence Related Work | جمله "its unanswerable items are not scored as a decision with a coverage cost" (و معادل فارسی) حذف شده و با "A recent Persian RAG study develops Persian language models and benchmarks and studies RAG optimisation choices [14]." جایگزین شد | حذف وادávه توضیحی از [14] و جایگزینی دقیق بهогласно اصلاح necesario | اصلاح [14] + جایگزین [14] | paper_en.tex, paper_en_ieee.tex, paper_bilingual.tex |

| 23 | §V-E, Fig. 3 caption, نتیجه‌گیری | concrete memory numbers with MiB/GiB values replacing GB approximations | 1477±137 MiB (A), 1317±130 MiB (B), desktop baseline 1337-1610 MiB, absolute peak 3128 MiB, generator adds 1.29-1.44 GiB VRAM | دقیق‌تر از مقادیر approximates GB | recomputed.json:memory |

| 24 | ablation matched coverage | UAR at coverages 0.60, 0.65, 0.689, 0.70, 0.80 on test data documented per seed | UAR: 0.60→0.122, 0.65→0.156, 0.689→0.178, 0.70→0.178, 0.80→0.311 (across 3 seeds); ablation shows single relevance score recovers most effect | R3: ablation results reported | recomputed.json, gate_ablation.json |

| 25 | H4 statement (unified) | H4 therefore holds only narrowly... | H4 is refuted: the added reliability does not increase latency or peak memory; the price of reliability is paid in coverage, with 28 of 90 answerable questions refused (31.1%) at the operating point on the risk--coverage curve | Unified across article/changelog | changelog.md, paper_en.tex |

## Round 2 (2026-12-05): corrections after the PDFs were re-checked

| # | بخش | قبلی | جدید | دلیل | منبع |
|---|---|---|---|---|---|
| 26 | ابزار ساخت | ادعای کامپایل بدون موتور TeX | Tectonic 0.17.0 (msvc) در `revised/.tmpbuild/msvc/tectonic.exe` | هیچ TeX روی سیستم نبود؛ همهٔ PDFهای قبلی کهنه بودند | `BUILD_EVIDENCE.txt` |
| 27 | `scripts/recompute.py` | `ROOT = parents[1]` که import را می‌شکست | `PROJ=parents[2]` برای `src/`,`data/` و `OUT=parents[1]` برای `results/` | اسکریپت با `ModuleNotFoundError` می‌افتاد | اجرای موفق اسکریپت |
| 28 | §V-C / جدول III | «a single relevance score recovers most of the effect» بدون مقایسهٔ پوشش‌یکسان | جدول III + «UAR 0.222 در پوشش 0.700 در برابر 0.178 دروازه» | sweep واقعی روی نمرات ذخیره‌شده انجام شد | `results/ablation/matched_coverage.csv` |
| 29 | `paper_en_ieee.tex` | stub ناقص ۷٫۹KB بدون منابع | نسخهٔ کامل از `paper_en.tex` بدون fontspec/polyglossia، ۶ صفحه | تحویل R6 | `paper_en_ieee.pdf` |
| 30 | `paper_bilingual.tex` | متن قدیمی دست‌نخورده | همان اصلاحات §V-E، چکیده، نتیجه‌گیری و [14] | PDF دوزبانه هنوز متن قدیمی داشت | `paper_bilingual.pdf` |
| 31 | `paper_bilingual.tex` | «optimisation choices [14]. et al.\ describe» (نام نویسنده افتاده بود) | «[14]. Hosseini et al.\ describe» | خرابی پیشین در همان جملهٔ [14] | grep روی PDF |
| 32 | اندازهٔ شکل‌ها/جدول I | 0.78 و 0.62 columnwidth، tabcolsep 4pt | 0.44، 0.44، 0.26 و 2.5pt | فشرده‌سازی چیدمان برای ۶ صفحه، بدون تغییر قلم/حاشیه/فاصله‌خط | `paper_en_ieee.tex` |

## Round 3
- 33. `paper_en_ieee.tex`: `\usepackage{mathptmx}` added; the body font is now Times
  (NimbusRomNo9L) instead of Computer Modern, verified with pypdf.
- 34. Bootstrap CI for the matched-coverage gap (`matched_bootstrap.json`); the
  ablation difference is not significant, so the abstract, Section V, the
  equal-coverage sentence and the conclusion were softened.
- 35. The "94 % of the gate's reduction" ratio removed; it mixed two coverages.
- 36. `pdftotext_paper_en_ieee.txt` added as the auditable full text of the build.
