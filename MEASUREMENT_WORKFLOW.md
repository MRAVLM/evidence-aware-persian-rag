# Measurement repair workflow (article edits gated on table approval)

Run from this repository root. Historical `results/`, predictions and article sources
are read-only inputs. New files are written exclusively with create-only mode under
`results/measurement_revision_v1/`; use another `--out` path for another run rather than
replacing earlier tables.

```bash
mkdir -p /tmp/run
python -m src.reproduce_measurements snapshot --out /tmp/run
python -m unittest discover -s tests -v
python -m src.reproduce_measurements run --out /tmp/run
python -m src.reproduce_measurements show --out /tmp/run
python -m src.measurement_supplements --out /tmp/run
python -m src.reproduce_measurements preservation --out /tmp/run
```

## Human-only abstention annotations

1. The `annotation/dev_B_canonical_plus_extra.csv` file contains the requested B
   candidates; the `dev_all_systems_review.csv` supplement includes the remaining
   legacy refusals. No proposed verdict is filled in. Extra text is not assumed
   to be an answer: the prompt permits an explanation of missing information.
2. A **human**, working from DEV only, supplies `pure_abstain`, `hybrid_answer` or
   `answer_only`, `annotator_id`, and a written annotation policy. Canonical-only
   responses are not silently pre-labelled either. Candidate selection is
   overinclusive. `model_suggested_label` in these files is the model's suggestion
   and `observed_shape` is measured from the output text; neither is a label.
3. The completed DEV CSV and written policy must be locked with hashes before
   test labels or strict test results are consumed. A test export is a queue only,
   not a dataset for designing or modifying the policy. The policy can be labelled
   "missing information explanation is allowed" only if the human defines it.
4. A human labels TEST using that same locked policy. Any uncertainty is returned
   to the human, not inferred by the agent. The original model's judgement or the
   audit assistant's examples are not human labels.
5. Until these inputs arrive, the label-based strict numbers remain **نیازمند ورودی
   کاربر**. A label-free strict reading is reported instead: the refusal must be the
   whole output (`src/strict_lenient.py`, `decisions_strict_lenient.csv`), which needs
   no annotation and cannot be tuned on test.
   Supplied labels also feed DEV-only regression tests via `HUMAN_DEV_LABELS`.

Missing dev seed files must be supplied; no additional model runs are performed
to fabricate a complete historical dev experiment.

## Gold/citations and taxonomy

`span_gold` requires the full normalized evidence span inside a gold-document
chunk. The older overlap rule is `lexical_proxy`. This is a literal-span metric,
not a semantic adjudication of alternative supporting passages. Micro and macro
precision are both exported. Numeric bracket references, including out-of-range
ones, stay in the citation-precision denominator. Duplicates are retained.

Taxonomy reports the numeric-only change separately from numeric + span-gold
changes, holding lenient decisions, legacy grounding and error precedence fixed.
Before extracting numbers, numeric bracket citations are removed from the answer
and both answer/evidence are normalized with the same function. No additional
tokenization, grounding or decimal parser threshold is selected using TEST.

## Gate benchmark input contract

The command below requires **real stored embeddings**, not reconstructed scores,
random arrays or downloaded/re-encoded replacements. The chunk/query matrices
must contain normalized vectors and have matching JSON ID order arrays.

```bash
python -m src.reproduce_measurements benchmark --chunk-vectors PATH_TO_CHUNK_NPY --chunk-ids PATH_TO_CHUNK_IDS_JSON --query-vectors PATH_TO_QUERY_NPY --query-ids PATH_TO_QUERY_IDS_JSON
```

The benchmark excludes file loading and encoding. It performs a warm-up pass,
then real feature arithmetic for every test question across repeated passes,
storing all raw timings and per-question median/p95. Generation latency remains
a **composite estimate** until an actual full C run is measured. The replay timer
is never called a feature-computation timer.

## Ablation/bootstrap estimands

Variant d has `w3=0, w2=1-w1`; e searches the full simplex. Only DEV selects
weights and operating thresholds, saved in `ablation_dev_lock.json` before test
evaluation. Features remain archived values; this rerun does not claim fresh
embeddings.

The matched-coverage diagnostic is explicitly not a deployed threshold fit.
Two intervals are exported, with identical paired draws across compared scores:

- **Rethresholded matched coverage**: stratified answerable/IE resampling; recompute
  each score's answerable quantile threshold in each resample. Weights stay fixed.
- **Conditional fixed threshold**: resample paired items, retaining the original
  quantile-derived thresholds. Uncertainty is conditional on those thresholds.

Ties are all accepted. Achieved coverage and its interval are retained rather
than breaking ties based on an IE outcome. Definitions are stored with the
machine-readable tables in `bootstrap_estimands.json`.

## Article revision

The tables above were produced first and the article was revised afterwards. Every
edited sentence and every new count is listed in
`results/measurement_revision_v1/article_revision_log.md`, with the file each value
comes from; `paper/paper_en_ieee.pdf` is the rebuilt 6-page PDF (md5 in the log).
Judge re-adjudication still needs a truly masked, deduplicated sample and the actual
second model's exact identity/prompt, which are not recoverable from the archive and
are therefore not guessed.
