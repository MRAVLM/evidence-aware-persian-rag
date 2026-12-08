# توضیح جدول‌های قبل/بعد

## ارجاع‌ها؛ تجمیع همهٔ seedها (micro واقعی با مجموع صورت/مخرج)

| system | historical_valid_refs_only_micro | historical_valid_refs_only_macro | lexical_proxy_micro | lexical_proxy_macro | span_gold_micro | span_gold_macro |
|---|---|---|---|---|---|---|
| baseline | 0.966667 | 0.966102 | 0.950820 | 0.950000 | 0.655738 | 0.650000 |
| prompted | 0.877551 | 0.902273 | 0.851485 | 0.890909 | 0.603960 | 0.641477 |
| evidence_aware | 0.942857 | 0.941176 | 0.916667 | 0.914286 | 0.611111 | 0.600000 |

ستون historical فقط ارجاع‌های معتبر ذخیره‌شدهٔ قبلی را می‌شمارد. ستون‌های lexical_proxy و span_gold همهٔ ارجاع‌های عددی داخل کروشه، حتی خارج از top-k، را در مخرج دارند؛ ارجاع خارج از محدوده نادرست است. این اصلاح مخرج جدا از تغییر تعریف gold است.

خلاصهٔ tables_before_after.md برای سازگاری با مقاله، میانگین نرخ هر seed را نشان می‌دهد؛ این جدول جمع صورت/مخرج همهٔ seedها را نشان می‌دهد. macro این جدول هم میانگین بر پاسخ‌های دارای ارجاع در همهٔ seedهاست، نه میانگین سه macro با وزن مساوی.

## دامنهٔ taxonomy

after_numeric_only فقط دو اصلاح مشخص استخراج عدد را اعمال می‌کند؛ grounding و برچسب gold و تصمیم lenient تاریخی ثابت‌اند. after_numeric_and_span_gold علاوه بر آن، span_gold را وارد قاعدهٔ تقدم خطا می‌کند. بنابراین تغییر نام برخی wrong_abstentionها به retrieval_failure، کاهش تعداد خودداری واقعی نیست؛ فقط تغییر علتِ اصلی بر اساس تعریف span است.

نبود span عیناً یک شاخص متنی است و اثبات نمی‌کند شواهد هم‌معنا در قطعه‌ای دیگر وجود ندارد. گروه retrieval_failure در جدول span را با این قید بخوانید.

هیچ تصویر Fig.2 یا متن V-D قدیمی عوض نشده است. شمارش‌های جدید در taxonomy_counts.csv و تغییر هر رکورد در taxonomy_per_item.csv ثبت شده‌اند.

## وضعیت مرحله‌ها

| stage | status | reason |
|---|---|---|
| 1.1 candidates | partial | DEV seeds absent in input_inventory.csv; available outputs exported without semantic labels |
| 1.2 / 1.3 strict | نیازمند ورودی کاربر | No human DEV labels or human-authored DEV policy lock; no TEST human labels |
| 1.4 tests | partial | Former hybrid=True expectation removed; semantic DEV regression test skipped until HUMAN_DEV_LABELS |
| 2 span_gold and lexical_proxy | tables produced | Recall@1/5 and truncated MRR@5; micro/macro include invalid bracket refs; lenient decisions fixed |
| 3 numeric taxonomy | tables produced; strict pending | Numeric fix and numeric+span-gold counts separate; Figure 2 regenerated from taxonomy_per_item.csv |
| 4.1 actual gate benchmark | نیازمند ورودی کاربر | No stored chunk/query embedding matrices found; no synthetic timing |
| 4.2 latency label | done | C_latency_composite.csv labels composite estimates; abstract, Table I and Table VI captions, Section V-F and H4 say so |
| 5 ablation/bootstrap | tables produced | Dev-only d/e fit; paired stratified rethresholded and fixed-threshold intervals |
| 6 article/README/judge | done | Article, Figure 2, README and revision log updated after the tables; the second judge's exact model/version/prompt stay unrecorded and are not invented |
| 7 PDF/pdfinfo/fonts/grep | done | paper_en_ieee.pdf rebuilt: 6 pages, md5 508a2bbc86fceccc0303a64c3aec79bb (text sha256 69435c72cd7c), 0 overfull boxes, 0 missing characters, Amiri 31 glyphs, removed strings grepped absent |
