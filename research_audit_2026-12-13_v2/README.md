# Audit package, 13–14 December 2026

Public portion of a local scientific audit of the IEEE manuscript
`paper_en_ieee.pdf` in this repository. The package is a proposal on a separate
branch; it does not modify `main` and does not replace the release paper.

- Base commit: `9e7a96c0b305c26fab7269b63651df93b7ff9cf1`.
- No model was executed, downloaded or installed for this audit.
- No human annotation was produced. The human-evaluation sheets are deliberately
  not published: TEST must stay locked until two independent coders finish DEV and
  the coordinator locks a written policy.

## Contents

| Path | Contents |
|---|---|
| `manuscript/paper_en_ieee.tex` | revised IEEE manuscript |
| `manuscript/paper_en_ieee.pdf` | 6-page compiled PDF (IEEEtran, Letter), revision of 26 December 2026 |
| `manuscript/refs.bib`, `manuscript/figures/fig_risk.png` | bibliography and Fig. 1 |
| `reports/02_FINAL_REPORT_fa.md` | final report: priority issues, corrections, human-sheet plan, PDF match, remaining limits and readiness |
| `reports/01_PRE_EDIT_AUDIT_AND_PLAN_fa.md` | pre-edit audit and plan |
| `reports/manuscript_changes_vs_baseline.diff` | every changed LaTeX line against the release paper |
| `reports/independent_metrics.json` | independent UAR/coverage/judge and paired C−B re-derivation (73/73 checks) |
| `reports/independent_extra_checks.json` | independent live-run, memory and diagnostic re-derivation |
| `reports/pdf_source_match.json` | fonts, page geometry, overfull boxes and PDF-vs-source text comparison |
| `reports/preservation_check.json` | final preservation state of the original repository |
| `reports/03_PRESERVATION_AND_CONCURRENCY_NOTE_fa.md` | explanation of that preservation result |
| `human_evaluation_protocol_fa.md` | two-coder annotation, agreement and adjudication protocol |

## What the audit found

The headline decision numbers reproduce from the raw prediction files: 100/100
numeric claims in the repository's checker, 127/127 printed table cells, 26/26
live-scope checks and 73/73 independent checks. One claim was corrected after
independent review: pooled mean gate score S was 0.676/0.856/0.555 in the
previous PDF and could not be reproduced from the released predictions; the
archived test gate outputs give 0.653 (refused answerable), 0.860 (passed
answerable) and 0.542 (IE). The three values are now checked by
`verify_numbers.py`. No other headline number was changed.

The scientific interpretation is bounded, not enlarged:

- UAR is the answer rate on construction-labelled insufficient-evidence items
  under a textual refusal detector; it is not claim-level hallucination or a
  general hallucination-reduction measure.
- Judge acceptance is conditional on answering and is not human-validated
  accuracy. The judge is from the generator's family; a 3B same-family check
  agreed on 27/50 items (κ = 0.161) and accepted 22/50 versus 45/50.
- The Live run is one cross-backend run. Its 0.398 s/query is the sum of timed
  stages executed in separate retrieval and generation phases, not continuous
  request latency. The +2076 MiB GPU figure is sampled system-wide over the run,
  not process-attributed full-stack peak memory.
- Top-five agreement is 176/180 as sets and 165/180 as ordered lists; gate
  decisions agree 180/180.
- The multi-feature gate has no established advantage over relevance alone:
  matched-coverage intervals include zero and the ordering reverses at coverage
  0.8. The conflict cue received zero weight.

## Build

From the directory holding the manuscript, with a local Tectonic and its cached
resources:

```powershell
tectonic --only-cached --keep-logs paper_en_ieee.tex
```

The 26 December 2026 revision was compressed from 7 to 6 pages (tighter prose,
compact table/figure layout; all tables, the figure, all 22 references and every
reported number remain). Its build has zero errors, zero overfull boxes and zero
missing characters; the 7-page build of 13 December 2026 had seven underfull-box
warnings and identical extracted text to its source copy (36,634 characters).
The current 6-page PDF has 34,862 extracted characters, sha256
`e4b43ff8afd83e3a232df493d27aca45c8b90f7843ebeb5f4b790c86f10f766c`, and its
AI-use declaration is on page 6. The old 7-page Word export was removed and an
editable Word copy was rebuilt from the final 6-page TeX source
(`paper/evidence-aware-persian-rag/evidence-aware-persian-rag.docx`); the PDF
is the authoritative version. Decisions, open items, the mean-S correction and
its evidence log (`reports/mean_s_evidence_2026-12-27.txt`) are recorded in
`docs/research_decisions_2026-12-26_fa.md`.

## Scope

This branch is not a claim that the paper is ready for a strong peer-reviewed
claim of hallucination reduction, human-level accuracy or deployment efficiency.
It is suitable as a cautious preprint and as a basis for review. Human
validation, a crossed runtime/quantisation design, repeated process-attributed
profiling and external-domain testing remain future work.
