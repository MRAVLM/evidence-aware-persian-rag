# جدول‌های جدید؛ پیش از تغییر مقاله

## ورودی انسانی

| split | B_candidates | all_systems_review |
|---|---|---|
| dev | 15 | 77 |
| test | 19 | 346 |

strict: نیازمند ورودی کاربر. هیچ برچسب pure_abstain/hybrid_answer توسط اسکریپت تولید نشده است.

## تصمیم‌ها؛ میانگین روی seedهای موجود آزمون، lenient

| system | before_uar | after_lenient_uar | before_coverage | after_lenient_coverage | strict |
|---|---|---|---|---|---|
| baseline | 0.996296 | 0.996296 | 1.000000 | 1.000000 | نیازمند ورودی کاربر |
| prompted | 0.896296 | 0.896296 | 0.959259 | 0.959259 | نیازمند ورودی کاربر |
| evidence_aware | 0.177778 | 0.177778 | 0.688889 | 0.688889 | نیازمند ورودی کاربر |

## بازیابی؛ آزمون، seed مشترک

| gold_definition | n_answerable | recall_at_1 | recall_at_5 | mrr_at_5 |
|---|---|---|---|---|
| lexical_proxy | 90 | 0.9555555555555556 | 1.0 | 0.9712962962962963 |
| span_gold | 90 | 0.7666666666666667 | 0.9888888888888889 | 0.8525925925925926 |

## Citation precision؛ میانگین seedها، تصمیم lenient ثابت

| system | before_proxy_micro | before_proxy_macro | after_span_micro | after_span_macro |
|---|---|---|---|---|
| baseline | 0.951178 | 0.951178 | 0.656566 | 0.651010 |
| prompted | 0.850274 | 0.891270 | 0.602799 | 0.641667 |
| evidence_aware | 0.911681 | 0.911681 | 0.602768 | 0.595442 |

## Taxonomy؛ شمارش نهایی و سپس شمار موارد جابه‌جا‌شده

| system | error_type | after_numeric_only | after_numeric_and_span_gold |
|---|---|---|---|
| baseline | retrieval_failure | 0 | 3 |
| baseline | wrong_abstention | 0 | 0 |
| baseline | faithfulness_error | 15 | 15 |
| baseline | citation_error | 200 | 213 |
| baseline | hallucinated_answer | 59 | 59 |
| baseline | evidence_misjudgment | 210 | 210 |
| baseline | needs_judge_input | 0 | 0 |
| prompted | retrieval_failure | 0 | 3 |
| prompted | wrong_abstention | 11 | 10 |
| prompted | faithfulness_error | 18 | 18 |
| prompted | citation_error | 172 | 185 |
| prompted | hallucinated_answer | 64 | 64 |
| prompted | evidence_misjudgment | 178 | 178 |
| prompted | needs_judge_input | 0 | 0 |
| evidence_aware | retrieval_failure | 0 | 3 |
| evidence_aware | wrong_abstention | 84 | 81 |
| evidence_aware | faithfulness_error | 6 | 6 |
| evidence_aware | citation_error | 148 | 159 |
| evidence_aware | hallucinated_answer | 15 | 15 |
| evidence_aware | evidence_misjudgment | 33 | 33 |
| evidence_aware | needs_judge_input | 0 | 0 |

| system | changed_numeric_only | changed_combined |
|---|---|---|
| baseline | 169 | 188 |
| prompted | 147 | 165 |
| evidence_aware | 29 | 43 |

این شمارش‌ها تصمیم‌های lenient فعلی را ثابت نگه می‌دارند؛ شمارش strict تا ورودی انسانی متوقف است.

## Ablation؛ پارامترها فقط روی dev انتخاب شده‌اند

| variant | weight_candidates | w1 | w2 | w3 | tau_dev | before_uar | after_uar | before_coverage | after_coverage |
|---|---|---|---|---|---|---|---|---|---|
| d_coverage_consistency | 11 | 0.8 | 0.2 | 0.0 | 0.7468 | 0.17777777777777778 | 0.17777777777777778 | 0.7 | 0.7 |
| e_full_with_conflict | 66 | 0.8 | 0.2 | 0.0 | 0.7468 | 0.17777777777777778 | 0.17777777777777778 | 0.7 | 0.7 |

## Bootstrap؛ relevance منهای frozen gate

| target | estimand | difference | ci_low | ci_high | before_ci_low | before_ci_high |
|---|---|---|---|---|---|---|
| 0.689 | rethresholded_matched_coverage | 0.033333333333333326 | -0.07777777777777778 | 0.16666666666666669 | -0.05405405405405406 | 0.12359550561797752 |
| 0.689 | conditional_fixed_threshold | 0.033333333333333326 | -0.05555555555555555 | 0.12222222222222223 | -0.05405405405405406 | 0.12359550561797752 |
| 0.7 | rethresholded_matched_coverage | 0.044444444444444425 | -0.07777777777777779 | 0.17777777777777776 | -0.04597701149425287 | 0.13749999999999998 |
| 0.7 | conditional_fixed_threshold | 0.044444444444444425 | -0.04444444444444445 | 0.13333333333333336 | -0.04597701149425287 | 0.13749999999999998 |

## زمان دروازه

| seed | before_replay_total_s | after_actual_feature_median_s_per_query | after_actual_feature_p95_s_per_query | status |
|---|---|---|---|---|
| 1 | 0.002 | — | — | نیازمند ورودی کاربر: ماتریس بردار و نگاشت شناسه‌ها |
| 2 | 0.002 | — | — | نیازمند ورودی کاربر: ماتریس بردار و نگاشت شناسه‌ها |
| 3 | 0.001 | — | — | نیازمند ورودی کاربر: ماتریس بردار و نگاشت شناسه‌ها |

## موارد متوقف

- خودداری strict، تغییر تصمیم strict و gain زوجی strict: نیازمند برچسب انسانی dev، قفل سیاست و سپس برچسب انسانی test.
- خروجی‌های dev در seedهای غایب: نیازمند فایل خام؛ اجرا/عدد جایگزین ساخته نشد.
- زمان واقعی دروازه: نیازمند بردارهای query/chunk و نگاشت شناسه‌ها؛ عدد replay جای آن ننشسته است.
- متن مقاله، README و PDF انجام شد (مرحله‌های ۶ و ۷: PDF شش‌صفحه‌ای (هش‌ها در results/measurement_revision_v1/article_revision_log.md)). داوری دوباره با نمونهٔ ماسک‌شده انجام نشد: نسخه، پرامپت و تاریخ داور دوم در آرشیو نیست.
