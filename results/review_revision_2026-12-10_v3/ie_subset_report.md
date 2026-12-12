# IE construction sensitivity (archived outputs, no new models)

Policies are frozen on DEV; no subgroup-specific threshold is fitted. UAR is conditional on the IE subset.
Coverage always uses the SAME 90 answerable questions, not the IE subset. Seeds are not independent questions.
Wilson 95% intervals are per seed, not pooled over copied gate decisions.

| group | system | answered IE (seed 1) | UAR | 95% Wilson interval | coverage (90 answerable) |
|---|---|---:|---:|---|---:|
| search_note_only | baseline | 52/52 | 1.0000 | [0.9312, 1.0000] | 1.0000 |
| search_note_only | prompted | 45/52 | 0.8654 | [0.7473, 0.9332] | 0.9111 |
| search_note_only | evidence_aware | 14/52 | 0.2692 | [0.1677, 0.4025] | 0.6889 |
| search_note_only | relevance_dev_frozen | 21/52 | 0.4038 | [0.2816, 0.5393] | 0.7222 |
| absent_term_list | baseline | 37/38 | 0.9737 | [0.8651, 0.9953] | 1.0000 |
| absent_term_list | prompted | 35/38 | 0.9211 | [0.7920, 0.9728] | 0.9111 |
| absent_term_list | evidence_aware | 2/38 | 0.0526 | [0.0146, 0.1729] | 0.6889 |
| absent_term_list | relevance_dev_frozen | 3/38 | 0.0789 | [0.0272, 0.2080] | 0.7222 |
| all_ie | baseline | 89/90 | 0.9889 | [0.9397, 0.9980] | 1.0000 |
| all_ie | prompted | 80/90 | 0.8889 | [0.8074, 0.9385] | 0.9111 |
| all_ie | evidence_aware | 16/90 | 0.1778 | [0.1125, 0.2694] | 0.6889 |
| all_ie | relevance_dev_frozen | 24/90 | 0.2667 | [0.1862, 0.3662] | 0.7222 |

Both abstention definitions and all three seeds are in ie_subset_metrics.csv; paired question bootstraps are in ie_subset_paired.csv.
This is a post-hoc sensitivity analysis, not independent validation. The subgroups differ in subtype/domain composition.
An empty absent-term list does NOT prove freedom from lexical construction bias or certify semantic insufficiency.
The construction uses answer-term absence, whereas the gate measures QUESTION-term overlap; they are related proxies, not the identical variable.
