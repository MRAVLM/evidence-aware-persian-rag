# evidence-aware-persian-rag

Public release bundle of the revised IEEE manuscript and its audit (14 December 2026).

Base commit of the repository: `9e7a96c0b305c26fab7269b63651df93b7ff9cf1`.
No model was executed, downloaded or installed for the audit, and no human
annotation was produced.

## Contents

| File | Description |
|---|---|
| `evidence-aware-persian-rag.pdf` | 7-page IEEEtran manuscript (Letter) |
| `evidence-aware-persian-rag.docx` | editable Word version: single column, 9 pages in Word, 5 real tables, 1 figure, 22 IEEE references |
| `evidence-aware-persian-rag.tex` | LaTeX source of the PDF |
| `refs.bib` | bibliography used by the source |
| `figures/fig_risk.png` | Fig. 1 (UAR–coverage operating curve) |
| `human_evaluation_protocol_fa.md` | two-coder annotation, agreement and adjudication protocol |
| `reports/` | audit reports, manuscript diff and machine-checkable verification JSONs |

## Scope of the claims

- UAR is the answer rate on construction-labelled insufficient-evidence items
  under a textual refusal detector. It is not claim-level hallucination and it
  does not measure general hallucination reduction.
- Judge acceptance is conditional on answering and is not human-validated
  accuracy. The judge is from the generator's family; a 3B same-family check
  agreed with it on 27/50 items (κ = 0.161).
- The separate Ollama run is one cross-backend run. Its 0.398 s/query sums timed
  stages executed in separate retrieval and generation phases; it is not
  continuous-request latency. Its +2076 MiB is a run-wide sampled system GPU
  delta, not process-attributed full-stack peak memory.
- Top-five agreement is 176/180 as sets and 165/180 as ordered lists; gate
  decisions agree 180/180.
- No multi-feature advantage over relevance alone is established: matched
  coverage intervals include zero and the ordering reverses at coverage 0.8.
  The conflict cue received zero weight.

## Verification summary

- 97/97 numeric claims in the repository checker, 127/127 printed table cells in the
  revised source, 26/26 live-scope checks, 44/44 deterministic reconciliation checks.
- 76 unit tests discovered: 74 pass, 2 skip because human labels and the external
  CPU prediction archive are absent.
- The mean archived gate score \(S\) remains an author-input conflict. The visible
  marker in the revised source must stay until the author selects the intended
  statistic.
- The PDF rebuild from a byte-identical source copy has identical extracted text
  (36,634 characters); all seven fonts are embedded; zero overfull boxes and
  zero missing characters.
- The Word file was opened and re-exported to PDF by Microsoft Word 16; all
  required strings, the Persian refusal and reference [22] are present, with
  96.8 % token overlap against the original PDF (the remainder is PDF
  hyphenation and math-glyph extraction).

## Checks and CI

Run `python src/check_tables.py`, `python src/check_table1.py`,
`python -m src.check_live_alignment` and `python -m src.reconciliation_checks` from
the repository root. The table and citation checks default to the revised bundle
source; pass `--tex paper/paper_en_ieee.tex` only for legacy compatibility.

The workflow at `.github/workflows/checks.yml` runs deterministic checks and an
XeLaTeX build on pushes, pull requests and manual dispatch. It does not run model
inference and does not download model weights. The final author-input gate fails
while mean \(S\) is unresolved. The `latex` job prints the SHA256 and byte size of
the committed release PDF and the CI-built PDF, compares them, and fails if they
are not byte-identical. It also prints the uploaded artifact metadata and build
hash in the workflow log.

`src/check_split_summary.py` independently recalculates the expected split-summary
counts from the raw DEV/TEST JSONL rows and `dataset_summary.json` construction
totals. It does not import or call the code that produced the checked-in summary.
The one-count mutation test and its failing log are kept in `check_logs/`. See the
repository README for the exact commands, skips, artifacts and branch-protection
settings.

## Not included

Human annotation sheets, sealed coordinator keys, raw logs and model weights are
not part of this bundle. TEST evaluation remains locked until two independent
coders complete DEV and the coordinator locks a written policy.
