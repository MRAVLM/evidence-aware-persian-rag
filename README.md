# Transparent Retrieval Thresholds for Abstention in Local Persian RAG

[![checks](https://github.com/MRAVLM/evidence-aware-persian-rag/actions/workflows/checks.yml/badge.svg)](https://github.com/MRAVLM/evidence-aware-persian-rag/actions/workflows/checks.yml)

Research package for **“Transparent Retrieval Thresholds for Abstention in Local
Persian RAG: A Controlled Replay-Based Evaluation.”** Earlier drafts used the title
“Evidence-Aware Abstention in Local Persian Retrieval-Augmented Generation”.

**Scope:** the historical tables remain an offline policy evaluation. A separate live
cross-backend run now exercises embedding, retrieval, gating and generation once; this
does not establish a general deployment-cost claim or human-validated accuracy.

## Review repair, 2026-12-10 — no installation or model download

- `results/review_revision_2026-12-10_v3/` — final supplement; v1/v2 attempts are
  explicitly incomplete. Historical predictions and measurement tables are unchanged.
- On the **52 IE questions without an absent-term list**, C answers **14/52**
  (UAR 0.2692), versus **2/38** (0.0526) with a list. Coverage stays 62/90 on the
  same answerable reference set. Subtype composition differs; this does not remove
  circularity or establish independent validity.
- Fresh generation using the **already installed** 1.5B Ollama model is recorded
  separately under `fresh_C_frozen_retrieval_seed*/`. Retrieval and gate scores
  remain frozen/replayed. Each seed made 78 generation calls (plus one warm-up);
  74/76/74 accepted outputs matched archived A exactly. **This is not an end-to-end
  C benchmark or evidence for H4**.
- A masked, deduplicated random 50-answer check using the **already installed**
  Qwen2.5-3B model agrees with the historical judge on **27/50** (κ = 0.1606).
  Acceptance changes from 45/50 to 22/50. Neither judge is ground truth; this is
  same-family model sensitivity, not human validation or corrected system accuracy.
- `results/review_revision_2026-12-10_v3/human_review/` contains separate
  **50-answer judge** and **50-question dataset**
  sheets for two independent human coders, with empty labels. Do not give coders
  `private_do_not_share_with_coders/` or model verdicts.
- Full audit, remaining blockers and commands: `reports/review_response_2026-12-10_fa.md`.

## Live cross-backend end-to-end run, 2026-12-11

- `results/live_e2e_2026-12-11_v1/` records a fresh Ollama BGE-M3 F16 embedding of all
  8,863 chunks, fresh DEV/TEST retrieval and gate features, DEV-only gate fit, and 78
  live Qwen2.5-1.5B generation calls. Historical `results/` predictions and tables
  were not overwritten.
- Top-five retrieval lists match the archived backend on 176/180 questions; the archived
  top-1 is present in the live top five for 180/180. The live DEV-fitted gate agrees with
  the archived test decisions on 180/180 (62/90 answerable and 16/90 IE accepted).
- Corpus indexing: 167.39 s. End-to-end latency across all 180 queries (including
  abstentions with no generation): mean 0.398 s, p50 0.030 s, p95 1.171 s; generated
  queries average 0.859 s. One-second system GPU sampling: 3,379 MiB baseline,
  5,455 MiB peak (+2,076 MiB). Python process RSS peak: 428.5 MiB; this excludes
  Ollama runner/server RAM and is not a process-attributed full-stack memory ceiling.
- This is a single cross-backend check (Ollama/llama.cpp F16 vs archived HuggingFace
  FP32), not a byte-identical reproduction or multi-seed deployment study. The optional
  Qwen2.5-3B judge accepted 28/62 generated answerable outputs; this is judge acceptance,
  not human-validated accuracy. See `summary.json`, `protocol.json`, and raw JSONL files.
- Existing Ollama models only; no installation or pull is required. If the desktop
  Ollama service points to another model store, start a local endpoint in PowerShell:

  ```powershell
  $env:OLLAMA_MODELS = "$env:USERPROFILE\.ollama\models"
  $env:OLLAMA_HOST = "127.0.0.1:11435"
  ollama serve
  ```

  Then run from `revised/` with the endpoint above:

  ```powershell
  python -m src.live_end_to_end --host http://127.0.0.1:11435 --out results/my_live_e2e --judge --judge-model qwen2.5:3b
  ```

Install the pinned check dependencies, then run from this directory:

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m src.review_supplement --out results/my_new_review
python -m src.local_validation generate --model qwen2.5:1.5b-instruct --seed 1 --out results/my_fresh_C
python -m src.local_validation judge --model qwen2.5:3b --package results/my_new_review --out results/my_second_judge
```

All new commands refuse existing output directories; missing Ollama models are
errors, never downloaded or silently substituted. The local experiments do not
replace historical table values.

- `paper/paper_en_ieee.pdf` — 6 pages, IEEEtran, TeX Gyre Termes (built from `paper/paper_en_ieee.tex`)
- `paper/figures/` — Fig. 1; the legacy error figure is not included in the paper
- `results/` — archived predictions and every table the paper quotes
- `results/measurement_revision_v1/` — the tables of the December 2026 measurement revision
- `results/measurement_revision_v2_rerun/` — a clean second run of the same pipeline (all 17 CSVs byte-identical)

The paper reports a **measurement revision** of an earlier draft: the abstention
definition, the gold-chunk definition, the numeric extraction in the error taxonomy,
the gate-cost measurement, and the ablation/bootstrap estimands were re-derived from
the raw files. `results/measurement_revision_v1/article_revision_log.md` lists every
sentence and number that changed and the file each new value comes from.

## Headline numbers (test split, 180 questions: 90 answerable, 90 IE; mean over three seeds)

| System | UAR | Abstention recall | Coverage | Mean wrong abstentions per seed |
|---|---|---|---|---|
| A: baseline RAG | 0.9963 | 0.0037 | 1.0000 | 0 |
| B: prompted RAG | 0.8963 | 0.1037 | 0.9593 | 3.67 (11 over three seeds) |
| C: evidence gate | 0.1778 | 0.8222 | 0.6889 | 28 (each seed) |

These are the shipped rule's decisions: a refusal match *anywhere* in the output counts,
so a refusal appended to an answer is scored as an abstention. A *strict* reading, which
needs no label, asks the refusal to be the whole output; under it B's UAR rises to 0.9556
and its coverage to 0.9889, A's single detector hit disappears (UAR 1.0000) and C is
unchanged at 0.1778 / 0.6889. This is a textual sensitivity rule, not semantic ground
truth: B's prompt permits a missing-information explanation. All 34 review candidates
await annotation; no human review labels or inter-annotator agreement are available.
`results/measurement_revision_v1/strict_lenient_estimates.csv` records
the label-free rules and the incomplete human-label variant separately.

Retrieval, citation precision and the error taxonomy are reported under two gold
definitions. With `span_gold` (the chunk contains the whole normalised evidence span)
chunk Recall@5 is 0.9889, Recall@1 0.7667 and MRR@5 0.8526; the historical 50 %-token
`lexical_proxy` gives 1.0000, 0.9556 and 0.9713.

## Layout

```
.
├── README.md, requirements.txt, MEASUREMENT_WORKFLOW.md
├── LICENSE (MIT, code), DATA_LICENSE (CC BY-SA 4.0, dataset)
├── configs/
│   ├── config.yaml            # single source: models, chunking, retrieval, generation, gate, prompts
│   ├── {retrieval,chunking,generation,gate}_config.json
│   └── prompts/*.txt          # the eight prompt strings, verbatim
├── data/
│   ├── splits/{dev,test}.jsonl, split_summary.json
│   └── processed/corpus.jsonl, corpus_summary.json, dataset_summary.json
├── paper/
│   ├── paper_en_ieee.tex, paper_en_ieee.pdf, refs.bib
│   └── figures/fig_risk.png   # Fig. 1; the error counts are Table IV, fig_errors.png is legacy
├── results/
│   ├── predictions/*.jsonl    # archived generations, three test seeds, one dev seed
│   ├── metrics/*.json         # archived metric files quoted by the paper
│   ├── measurement_revision_v1/   # new tables, annotation queues, raw command logs
│   ├── measurement_revision_v2_rerun/
│   └── review_revision_2026-12-10_v3/ # subgroup analysis, fresh generation, masked review
├── reports/                    # error analysis and current review-response report
├── src/                       # recompute, reproduce_measurements, figures, audits, config export
├── tests/                      # measurement and review-supplement regressions
└── docs/
```

## Reproducing the tables

Install the pinned dependencies from `requirements.txt`. Then run from this directory:

```powershell
python -m unittest discover -s tests -v
python src/verify_numbers.py                     # 97/97 headline checks against results/ and reports/
python src/check_table1.py                       # revised bundle Table I citation column
python src/check_tables.py                       # revised bundle printed Table cells (127/127)
python src/cohen_kappa.py --validate              # structure only, not human agreement
python -m src.check_live_alignment                # 26/26 live-scope checks from revised TeX
python src/check_split_summary.py                  # regenerates split summary from locked dev/test JSONL and fails on drift
python -m src.reconciliation_checks               # deterministic checks; mean-S remains open
python -m src.reconciliation_checks --enforce-author-decisions  # exits 1 until mean-S is resolved

# Optional legacy compatibility checks:
python src/check_table1.py --tex paper/paper_en_ieee.tex
python src/check_tables.py --tex paper/paper_en_ieee.tex

# For a fresh measurement derivation, choose a NEW output path:
New-Item -ItemType Directory -Path results/my_measurement_run
python -m src.reproduce_measurements snapshot --out results/my_measurement_run
python -m src.reproduce_measurements run --out results/my_measurement_run
python -m src.reproduce_measurements show --out results/my_measurement_run
python -m src.measurement_supplements --out results/my_measurement_run
python -m src.reproduce_measurements preservation --out results/my_measurement_run
```

The measurement pipeline writes create-only files in its output directory. The new
review and local-model commands also refuse an existing output directory. No archived
predictions or result tables need replacing. `results/measurement_revision_v2_rerun/`
is an earlier clean rerun whose 17 CSVs match v1 byte for byte. `src/recompute.py` and
`src/matched_bootstrap.py` are legacy derivations, not the repaired measurement entry points.

### Continuous integration (CI)

`.github/workflows/checks.yml` runs on pushes, pull requests and manual dispatch.
It uses Python 3.12.3 and the pinned packages in `requirements.txt`. It runs the
unit tests and deterministic checks against the revised bundle source, prints the
source hash, and builds the revised manuscript with Tectonic 0.17.0 (XeTeX), the
same engine used for the local release build. The PDF and TeX log are uploaded as
workflow artifacts. A second source-text check verifies the extracted PDF text.
`src/check_split_summary.py` independently recalculates the expected summary
counts from the raw locked dev/test JSONL rows and the construction totals in
`data/processed/dataset_summary.json`. It does not import or call the code that
produced the checked-in summary. One-count mutation drift exits 1; the pass and
drift logs are in `paper/evidence-aware-persian-rag/check_logs/`.

The `latex` job prints the SHA256 and byte size of the committed release PDF and
the CI-built PDF, compares them, and fails when they are not byte-identical. It
also prints the uploaded artifact name, id, URL and digest in the workflow log.

CI does not run model inference, download model weights, create human labels, or
perform visual inspection. The unit tests that need human labels or the external
CPU archive skip with an explicit reason. The final author-input gate exits nonzero
while the mean archived gate score \(S\) remains unresolved. CI therefore stays
failed while the author-input gate fails; it is not green, complete or
submission-ready, and a green CI result would not be a submission-readiness claim.

An administrator should require the `numbers` job and the `latex` job on the
default branch after the workflow has run. The author-input gate stays required
until the mean-S decision is recorded.

To build locally with the portable compiler used by the original author, run from
`paper/` (this local compiler is not redistributed):

```powershell
..\.tmpbuild\msvc\tectonic.exe --only-cached --keep-logs paper_en_ieee.tex
```

`--only-cached` forbids TeX resource downloads; a missing cached resource causes
failure. The portable compiler is local and not redistributed.

## Human labels are still required

`results/measurement_revision_v1/annotation/` holds overinclusive review queues. The
code fills no human verdict, and all `human_label` cells are now empty.

**Annotation correction (author-selected option B, 2026-12-11):** commit `ca3a7b6`
filled `human_label` for 15 DEV rows with values identical to the model suggestions;
their provenance was not verified. This working revision clears those values in all
four copies (60 cells), for inclusion in the next commit; **no commit was made by
this audit**. They were not used in any number reported in the paper. Only
`human_label` changed: `model_suggested_label`, identifiers, old attribution notes
and all other bytes are retained. Older annotation README/status/provenance records
are historical, not evidence of completed annotation. Byte-level evidence and the
new PDF identity are under `results/final_revision_2026-12-11/option_b_v1/`.

The queues are:

- `dev_B_canonical_plus_extra.csv` (15 rows) and `test_B_canonical_plus_extra.csv` (19 rows)
  — B review candidates selected for canonical refusals; four DEV outputs are
  refusal-only after removing a template prefix.
- `dev_all_systems_review.csv` (77) and `test_all_systems_review.csv` (346) — the
  remaining refusals and canonical-only cases.

A human fills `human_label` (`pure_abstain` / `hybrid_answer` / `answer_only`),
`annotator_id` and a written policy on **development only**, locks that policy, and only
then labels test. `model_suggested_label` holds model suggestions from the released text
and is not a label; `observed_shape` is measured from that text (refusal only, refusal
then content, answer then refusal). `HUMAN_DEV_LABELS=<path>` enables the semantic
regression test. The rule-based strict numbers are reported without any label;
`python -m src.strict_lenient` rebuilds them, including the label-based variant.

## Corpus provenance (incomplete by design)

Each corpus record stores the Persian article `title`, a `doc_id` and the chunk text, but
**no Wikipedia revision id (`oldid`) and no download date**: the crawler did not record
them. The passages are therefore CC BY-SA 4.0 text whose exact revision cannot be pinned
from this repository. Re-fetching the articles today gives a later revision; a diff would
separate crawler changes from later edits, and that diff was not run.

## What this package cannot reproduce

- **No end-to-end pipeline rerun.** The 2.3 GB BGE-M3 checkpoint and the generator weights
  are not redistributed. C's scores are replayed from the archived per-item scores
  (`replay_source`, `replayed` in the predictions); A and B's generations are archived.
  The new local helper can generate fresh C outputs if the configured Ollama model
  is already installed, but it still uses frozen retrieval and replayed gate scores.
- **No gate-feature timing.** The gate's feature cost needs the chunk/query embedding
  matrices, which were never stored. `results/measurement_revision_v1/gate_timing_before_after.csv`
  reports the requirement instead of a number, and C's latency is labelled a
  *composite estimate* (archived retrieval + A's generation + a replay of stored scores).
- **No dev seeds 2 and 3.** Only seed 1 exists for development; the paper's dev numbers
  are single-seed, and the ablation/bootstrap use the archived dev scores.
- **No exact legacy second-judge record.** The old re-adjudication is recorded at family level
  (“Claude”) only; version, prompt and run date were not stored, and the 30-row sample
  covers 23 distinct questions with C's rows repeating A's answers. The new 3B
  sensitivity run does archive its model digest, prompt, requests and raw verdicts.

## Configuration

Weights `(0.8, 0.2, 0.0)`, `τ* = 0.75`, `α = 0.5`, calibrated on development only and
never re-tuned on test. The development grid's argmax is `τ = 0.7468` with the same
development balanced accuracy as 0.75 and one more accepted answerable item; the paper
reports the frozen 0.75 and the ablation table reports both.

## Licence

Two licences, because the two halves of the repository are not the same kind of work:

- **Code** — `src/`, `tests/`, `configs/` and the scripts behind every table and figure:
  MIT, see `LICENSE`.
- **Data** — `data/splits/`, `data/processed/corpus.jsonl` and `results/predictions/`:
  CC BY-SA 4.0, see `DATA_LICENSE`. The corpus is Persian Wikipedia text, so the passages
  are a derivative work: attribute “Wikipedia contributors” with the article title stored
  on each record (and its fa.wikipedia.org link), and keep the share-alike condition.
- **Model weights** (Qwen2.5-1.5B-Instruct, BGE-M3) are not redistributed here and keep
  their own licences.

## Citation

```
@misc{marjani2026thresholds,
  title={Transparent Retrieval Thresholds for Abstention in Local Persian RAG:
    A Controlled Replay-Based Evaluation},
  author={Marjani, Amirali},
  note={Unpublished manuscript; local review revision, 10 December 2026},
  year={2026},
  url={https://github.com/MRAVLM/evidence-aware-persian-rag},
}
```
