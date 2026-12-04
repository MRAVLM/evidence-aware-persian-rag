# ممیزی ورودی‌ها و محیط (مرحله ۰)

## ۰-۱. فایل‌های ورودی که در این مخزن موجود بودند

| ورودی | مسیر | وضعیت |
|---|---|---|
| سورس LaTeX پیش‌نویس | `paper/draft.tex` (+ `draft.pdf`, `draft.aux`, `draft.bbl`, `draft.log`) | موجود |
| منابع پیش‌نویس | `paper/refs.bib` | موجود |
| شکل‌ها و جدول‌های پیش‌نویس | `paper/figures/`, `paper/tables/` | موجود |
| متون خام جست‌وجوی منابع | `paper/anthology_raw.txt`, `paper/arxiv_raw.txt` | موجود |
| پیش‌بینی‌های خام (jsonl، به‌ازای هر سیستم × split × seed) | `results/predictions/{baseline,prompted,evidence_aware}_{dev,test,pilot}_seed{1,2,3}.jsonl` + `.meta.json` | موجود |
| معیارهای محاسبه‌شده | `results/metrics/metrics_{dev,test,pilot}.json`, `metrics_*_per_run.json`, `main_table_{dev,test,pilot}.csv` | موجود |
| کالیبراسیون و تنظیم دروازه | `results/metrics/gate_calibration.json`, `gate_scores_dev.jsonl`, `gate_tuned.json`, `gate_tuned_dev_frozen.json` | موجود |
| آزمون‌های آماری و منحنی | `paired_bootstrap_test.json`, `seed_variance_test.json`, `risk_coverage_curve.json` | موجود |
| توافق داور | `results/metrics/judge_agreement_test.json` | موجود |
| تحلیل خطا | `results/metrics/retrieval_error_analysis.json`, `reports/error_analysis.json` | موجود |
| داده و splitها | `data/processed/{corpus,documents,chunk_index,dataset}.jsonl/json`, `data/splits/{dev,test,pilot,error_analysis}.jsonl`, `split_summary.json` | موجود |
| کد سامانه | `src/{retrieval,evidence_gate,text_utils,evaluation,analysis,generation,prompts,ingestion,main}.py` | موجود |
| کد آزمایش‌ها و تنظیم | `experiments/{run_baseline,run_prompted_rag,run_evidence_aware_rag,tune_gate,run_all}.py` | موجود |
| لاگ‌های اجرا | `logs/*.log` | موجود |
| پیکربندی | `config.yaml`, `requirements.txt` | موجود |
| گزارش‌های قبلی | `reports/*.md`, `reports/*.json` | موجود |

## ۰-۲. محیط اجرا (همان‌گونه که مشاهده شد)

- سیستم: Windows، پوستهٔ Git Bash.
- Python: 3.14 (`C:\Users\amir\AppData\Local\Programs\Python\Python314`). بازمحاسبه‌ها فقط با کتابخانهٔ استاندارد (و `json`/`statistics`) اجرا شدند؛ هیچ نصب تازه‌ای لازم نشد.
- LaTeX: `tectonic` (باینری محلی در `/tmp/texbin/tectonic.exe`، کش در `/tmp/tectonic-cache`)؛ برای نسخهٔ انگلیسی با کلاس `IEEEtran` و برای نسخه‌های فارسی/دوزبانه با `article` + `XeLaTeX`/`polyglossia`.
- **Ollama:** نصب است (`%LOCALAPPDATA%\Programs\Ollama`)، اما `ollama list` فهرست خالی برگرداند.
- **مدل‌ها:** پوشهٔ `models/` خالی است.
- **BGE-M3:** چک‌پوینت در دسترس نیست (نه در `models/`، نه کش‌شده).

### پیامد (قانون R2)
هر کاری که به یک مدل محلی زنده یا به چک‌پوینت BGE-M3 نیاز دارد، انجام نشد و در `revision_report.md` با عنوان «نیازمند ورودی کاربر» ثبت شده است:
1. اجرای مجدد متن (هر سیستم A/B/D) و هر run تازه؛
2. تعبیهٔ دوبارهٔ پیکره و بازمحاسبهٔ واقعی امتیازهای دروازه (C) به‌جای بازپخش؛
3. سیستم D (داور مبتنی بر LLM) به‌عنوان baseline مقایسه‌ای.

آنچه بدون مدل قابل انجام بود، انجام شد: بازمحاسبهٔ کامل معیارهای جدول I از `predictions`، حذف‌ویژهٔ (ablation) ویژگی‌های دروازه از نمرات منجمد، بازتولید سه شکل از دادهٔ خام، و بازسازی نرخ هم‌پوشانی واژگانی با همان تابع `src.text_utils.term_coverage`.
