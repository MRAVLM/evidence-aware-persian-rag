# Requested-section consistency audit

Live source: `results/live_e2e_2026-12-11_v1/summary.json`.
Latency: `generation.per_query_total_s.mean=0.3983`, printed to 0.398 s/query.
System GPU: baseline=3379.0, sampled peak=5455.0, delta=2076.0 MiB.
Gate agreement: `decisions.agreement_refit_vs_archived=180`, `n_test=180`.
F16 describes embeddings (protocol.json); generator is Q4_K_M, not F16.

| Section | Initial ambiguity | Final scope |
|---|---|---|
| Introduction H4/Contributions | H4 partly tested but no explicit live/composite latency split | 0.398 live, 0.44 historical composite; sampled GPU scope and limited live contribution |
| IV-C | 'These are not fresh, whole-stack measurements' could cover all experiments | explicitly Table I only; separate 0.398 live versus 0.44 composite |
| IV-F | shared retrieval/replay wording could cover separate live path | historical/Table I scope; fresh embeddings/features/live generation stated independently |
| V-E | live run mentioned without latency in the same paragraph | separately 0.398 live and 0.44 composite; no improvement or repeated-comparison claim |
| Table I caption/footnote | C full-stack memory unmeasured without historical qualifier | historical runs only; separate live GPU sampling and omitted Ollama CPU RSS; rounding sentence moved here |
| Table V | C 'not measured' could be read as no live evidence | 'hist.' memory row plus live latency=0.398 and sampled system GPU delta=2076 rows |
| Conclusion | live measurements unnamed numerically | 0.398/0.44 separated; 2076 sampled system GPU, not process-attributed full-stack peak |

No H4 'untested' or 'could not be tested' statement exists in the rebuilt paper.
Remaining 'not measured/unmeasured' claims concern historical C VRAM or process-attributed full-stack peak memory, not live latency.
Limitations (v) is retained; the entire Limitations paragraph is unchanged while the DEV decision is pending.

## Pagination compression (no layout changes)

First build: 7 pages, one overfull hbox from a long Table V label.
Final: 6 pages; source preamble, font sizes, margins, leading and column widths unchanged.
Compressed repeated clauses in Introduction H4/Contributions, IV-F replay/supplement discussion, Table I footnote, Table V caption, V-E accounting and Conclusion.
Table V row labels shortened to 'hist.'; no numeric table cell was removed or changed, and two live rows were added.
