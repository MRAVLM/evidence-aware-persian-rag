# Evidence-Aware Abstention in Local Persian RAG

Research package for the IEEE conference paper **“Evidence-Aware Abstention in Local
Persian Retrieval-Augmented Generation: A Controlled Evaluation of Answerable and
Insufficient-Evidence Queries.”**

- `paper/paper_en_ieee.pdf` — 6 pages, IEEEtran, TeX Gyre Termes (built from `paper/paper_en_ieee.tex`)
- `paper/figures/` — the two figures the paper includes
- `results/` — archived predictions and every table the paper quotes
- `results/measurement_revision_v1/` — the tables of the December 2026 measurement revision
- `results/measurement_revision_v2_rerun/` — a clean second run of the same pipeline (all 17 CSVs byte-identical)

The paper reports a **measurement revision** of an earlier draft: the abstention
definition, the gold-chunk definition, the numeric extraction in the error taxonomy,
the gate-cost measurement, and the ablation/bootstrap estimands were re-derived from
the raw files. `results/measurement_revision_v1/article_revision_log.md` lists every
sentence and number that changed and the file each new value comes from.

## Headline numbers (test split, 180 questions: 90 answerable, 90 IE; mean over three seeds)

| System | UAR | Abstention recall | Coverage | Wrong abstentions |
|---|---|---|---|---|
| A: baseline RAG | 0.9963 | 0.0037 | 1.0000 | 0 |
| B: prompted RAG | 0.8963 | 0.1037 | 0.9593 | 11 |
| C: evidence gate | 0.1778 | 0.8222 | 0.6889 | 28 (each seed) |

These are the shipped rule's decisions: a refusal match *anywhere* in the output counts,
so a refusal appended to an answer is scored as an abstention. A *strict* reading, which
needs no label, asks the refusal to be the whole output; under it B's UAR rises to 0.9556
and its coverage to 0.9889, A's single detector hit disappears (UAR 1.0000) and C is
unchanged at 0.1778 / 0.6889. The 34 candidate outputs can also be labelled
`pure_abstain` / `hybrid_answer` / `answer_only`; those labels are still a human approval
away, and `results/measurement_revision_v1/strict_lenient_estimates.csv` carries all
three definitions side by side.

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
│   └── measurement_revision_v2_rerun/
├── reports/error_analysis.json
├── src/                       # recompute, reproduce_measurements, figures, audits, config export
├── tests/test_measurement_fixes.py
└── docs/
```

## Reproducing the tables

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v          # 17 tests, 1 skipped without human labels

mkdir -p /tmp/run && python -m src.reproduce_measurements snapshot --out /tmp/run
python -m src.reproduce_measurements run    --out /tmp/run
python -m src.reproduce_measurements show   --out /tmp/run
python -m src.measurement_supplements       --out /tmp/run

python src/figures.py                            # Fig. 1 (fig_risk.png); Table IV needs no figure
python src/verify_numbers.py                     # 60/60 checks against results/ and reports/
python src/check_table1.py                       # Table I citation column vs Section IV-D definition
python src/check_tables.py                       # every printed cell of Tables I-V vs results/ (119 cells)
python -m src.export_config                      # regenerate configs/ from configs/config.yaml
cd paper && tectonic --keep-logs paper_en_ieee.tex
```

New output paths are create-only: the pipeline refuses to overwrite an existing
directory, so an earlier table set stays intact. `results/measurement_revision_v2_rerun/`
is the result of running the block above with `--out results/measurement_revision_v2_rerun`
and diffing the 17 CSVs against v1 (identical).

## Human labels are still required

`results/measurement_revision_v1/annotation/` holds overinclusive review queues. No
verdict is filled in by the code:

- `dev_B_canonical_plus_extra.csv` (15 rows) and `test_B_canonical_plus_extra.csv` (19 rows)
  — B outputs containing the canonical refusal **plus** other text.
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

- **No end-to-end generation.** The 2.3 GB BGE-M3 checkpoint and the generator weights
  are not redistributed. C's scores are replayed from the archived per-item scores
  (`replay_source`, `replayed` in the predictions); A and B's generations are archived.
- **No gate-feature timing.** The gate's feature cost needs the chunk/query embedding
  matrices, which were never stored. `results/measurement_revision_v1/gate_timing_before_after.csv`
  reports the requirement instead of a number, and C's latency is labelled a
  *composite estimate* (archived retrieval + A's generation + a replay of stored scores).
- **No dev seeds 2 and 3.** Only seed 1 exists for development; the paper's dev numbers
  are single-seed, and the ablation/bootstrap use the archived dev scores.
- **No exact second-judge record.** The re-adjudication is recorded at family level
  (“Claude”) only; version, prompt and run date were not stored, and the 30-row sample
  covers 23 distinct questions with C's rows repeating A's answers.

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
@conference{marjani2026evidence,
  title={Evidence-Aware Abstention in Local Persian Retrieval-Augmented Generation:
    A Controlled Evaluation of Answerable and Insufficient-Evidence Queries},
  author={Marjani, Amirali},
  booktitle={IEEE Conference},
  year={2026},
  url={https://github.com/MRAVLM/evidence-aware-persian-rag},
}
```
