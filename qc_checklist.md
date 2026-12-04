# QC checklist — Evidence-Aware Abstention in Local Persian RAG

Filled by hand at the end of the study; every checked box points to the file that proves it.
Status values: ✅ done (file/proof), ⏳ pending / not executed, ✖ failed & fixed (note what happened).

## Data and corpus

| item | status | proof |
| --- | --- | --- |
| 304 documents from 3 domains, per-article provenance (title, page id, revision id + timestamp, URL, licence) | ✅ | `data/processed/documents.jsonl`, `corpus_summary.json` |
| 8,863 chunks (≤110 words, 20-word overlap, sentence-packed) | ✅ | `corpus_summary.json` |
| 300 dataset items: 150 answerable / 150 IE, 100 per domain, 3 IE subtypes, 3 difficulty levels | ✅ | `dataset_summary.json` |
| answerable items: gold answer + verbatim evidence span inside a single chunk (checked at build time) | ✅ | `scripts/build_dataset.py` assertion |
| IE items: abstention reason + answer terms absent from the corpus | ✅ | `scripts/check_absence.py`, batch validation |
| label audit: corpus-wide absent-term screen + retrieval screen; 5 label errors found and replaced | ✅ | `reports/ie_label_audit.json`, `data/processed/label_audit_decisions.jsonl` |
| splits stratified by label/domain/subtype: dev 90 (45/45, incl. 39 pilot), test 180 (90/90), error-analysis 30 (15/15), seed 42 | ✅ | `data/splits/*.jsonl`, `split_summary.json` |
| single-annotator limitation stated in the paper and README | ✅ | `paper/draft.tex` §IV-B, §V-F, README honesty notes |
| 59 unused pool items recorded | ✅ | `dataset_summary.json` (`unused_pool_items`) |

## Models and environment

| item | status | proof |
| --- | --- | --- |
| all components local (BGE-M3, Qwen2.5-1.5B Q4_K_M via Ollama, judge same model); no cloud/paid API | ✅ | `config.yaml`, `logs/run_test_seeds_gpu.log` |
| generator on the GPU (RTX 4060, 8188 MiB); model unloaded before each run so the VRAM baseline is the desktop | ✅ | `src/generation.py` (warm-up + `keep_alive: 0`), `results/predictions/*.meta.json` → `model.warmup_seconds`, `memory.baseline_vram_mb` |
| peak VRAM measured, not estimated | ✅ 1477 ± 137 MiB (A), 1317 ± 130 MiB (B) | `results/metrics/metrics_test.json` → `peak_vram_mb`; `paper/draft.tex` Table I |
| archived replication documented (Q4_0 / llama.cpp / 2 CPU cores) and not deleted | ✅ | `results/_archive_cpu_llamacpp/`, §V-B of the paper, L1 of the limitations |
| model + quantisation chosen in an 8-question probe before the pilot; reasons recorded | ✅ | `reports/model_selection_probe.json` (the probe's speed ranking is CPU-only, stated as such) |

## Runs and reproducibility

| item | status | proof |
| --- | --- | --- |
| every run logged with settings, wall time, memory | ✅ | `logs/run_test_seeds_gpu.log`, `*.meta.json` |
| prompts versioned (template hash in every prediction record); only B0→B1 revision, decided on the pilot | ✅ | `template_hash` field, `config.yaml` comments |
| gate tuned ONLY on dev (calibration, weights, tau); frozen before test | ✅ | `results/metrics/gate_tuned.json` (name=dev), `gate_tuned_dev_frozen.json` |
| test split never used for tuning decisions | ✅ | `experiments/tune_gate.py` docstring + pipeline order in README |
| retrieval fixed per split and shared by A/B/C | ✅ | `results/predictions/retrieval_test.jsonl`, identical `hits` in the three prediction files |
| seed 1, all three systems, 180/180, judged | ✅ | `*_test_seed1.jsonl`, `judge_*_test_seed1.jsonl` |
| seed 2, all three systems, 180/180, judged | ✅ | `*_test_seed2.jsonl`, `judge_*_test_seed2.jsonl` |
| seed 3, all three systems, 180/180, judged | ✅ | `*_test_seed3.jsonl`, `judge_*_test_seed3.jsonl` |
| mean ± std over three seeds on test | ✅ | `results/metrics/metrics_test.json` (`mean`/`std`/`values` per metric) |
| paired bootstrap per seed | ✅ | `results/metrics/paired_bootstrap_test.json` (`per_seed.1/2/3`) |
| seed effect measured (1 vs 2, 180 common items) | ✅ B 22 flips, A 1, C 0 | `results/metrics/seed_variance_test.json` |
| gate replay verified before use | ✅ 180/180 archived values reproduced, 0 mismatches | `--gate-scores` replay check; `"replayed": true` + `replay_source` in `evidence_aware_test_seed*.jsonl` |
| abstention detector: 26 unit tests pass | ✅ | `scripts/test_abstention_detector.py`, `logs/test_abstention_detector.log` |

## Metrics, tables, figures

| item | status | proof |
| --- | --- | --- |
| main table columns as specified (System, UAR, Abstention Recall, Answer Coverage, Answer Accuracy, Citation Precision, Latency, Peak VRAM) | ✅ | `paper/tables/main_test.{tex,csv}`, `paper/draft.tex` Table I |
| Peak VRAM cell for C: `n/a` + footnote (C loads no model, calls A's generator) | ✅ | same file |
| 5 figures: risk–coverage, UAR, coverage, error types, latency & VRAM | ✅ | `results/figures/fig1..fig5.png`, copies in `paper/figures/` |
| figure non-blank check | ✅ | non-white ratio 0.098 / 0.314 / 0.385 / 0.222 / 0.318 after regeneration |
| error analysis: 6 types, real examples, counted over three seeds (540 questions) | ✅ where the type occurs: retrieval_failure = 0 by measurement (recall 1.00) | `reports/error_analysis.json`, `reports/error_analysis_report.md` |
| judge validation on test (blind sample + independent adjudication + κ) | ✅ 26/30 = 87 %, κ = 0.73, 3 false positives, 1 false negative | `reports/test_judge_validation_sample.json`, `reports/test_manual_validation.json`, `results/metrics/judge_agreement_test.json` |
| every number in the paper traceable to a file | ✅ | `paper/draft.tex` §V vs `metrics_test.json`, `paired_bootstrap_test.json`, `seed_variance_test.json`, `risk_coverage_curve.json`, `gate_tuned_dev_frozen.json`, `retrieval_test.json`, `judge_agreement_test.json` |
| paper compiles and is 4–6 pages | ✅ 6 pages, no `??`, no `\todo` | `paper/draft.pdf` (tectonic 0.15.0, IEEEtran) |
| references: 15–20, all cited in the text | ✅ 20, all cited | `paper/draft.tex` + `paper/refs.bib` (bibliography prints only cited entries) |

## Golden-rule audit (no fabricated science)

| item | status | proof |
| --- | --- | --- |
| no result numbers written before the corresponding run finished | ✅ | §V rewritten only after the three GPU runs + the derived statistics; no `\todo{}` remains |
| no estimate presented as a measurement | ✅ | VRAM measured; the gate's 2.8 ms is labelled a CPU measurement; C's VRAM is `n/a` with the reason |
| the prompt's cross-runtime difference is reported as a confounded observation, not attributed | ✅ | `paper/draft.tex` §V-B, §V-F, L1 |
| negative results reported: conflict feature AUC 0.45 / weight 0, retrieval saturation, B0 over-abstention, prompt instability, judge weakness, C's conservative τ* | ✅ | `gate_tuned_dev_frozen.json`, `retrieval_test.json`, `seed_variance_test.json`, `judge_agreement_test.json`, `paper/draft.tex` §V |
| judge declared a measurement, not ground truth | ✅ | `paper/draft.tex` §IV-E, §V-F |
| outdated claims removed (single seed, "no GPU", "peak VRAM n/a as the only option") | ✅ | `paper/draft.tex` §IV-C, §IV-E, §V-B, §V-E, §V-F |

## Deliverables

| item | status |
| --- | --- |
| code repository (src, experiments, scripts, config) | ✅ |
| pilot + final datasets (jsonl) | ✅ |
| config.yaml | ✅ |
| raw results, tables, figures | ✅ `results/`, `paper/tables/`, `results/figures/` |
| error report | ✅ `reports/error_analysis_report.md` |
| paper PDF (6 pages, IEEEtran) | ✅ `paper/draft.pdf` |
| README updated with results + limitations | ✅ |
| limitations and future work list | ✅ `reports/limitations_and_future_work.md` |
| final Persian report | ✅ `reports/final_report_fa.md` |
| human judge validation, quantisation/runtime ablation, re-embedding of the corpus, conflicting-evidence class | ⏳ future work (see limitations L1–L4) |
