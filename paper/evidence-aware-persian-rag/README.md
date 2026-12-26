# evidence-aware-persian-rag

Public release bundle of the revised IEEE manuscript and its audit (14 December 2026).

Base commit of the repository: `9e7a96c0b305c26fab7269b63651df93b7ff9cf1`.
No model was executed, downloaded or installed for the audit, and no human
annotation was produced.

## Contents

| File | Description |
|---|---|
| `evidence-aware-persian-rag.pdf` | 6-page IEEEtran manuscript (Letter), revision of 26 December 2026 |
| `evidence-aware-persian-rag.docx` | editable Word version: single column, 5 real tables, 1 figure, 22 IEEE references, and the Declaration of AI Use section (text exported before the 6-page compression) |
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

## AI disclosure (26 December 2026)

- A `Declaration of AI Use` section appears before the References section
  (page 6 of the PDF), as required by the conference AI-use policy. Its text
  is identical to section 1-5 of the signed form.
- The filled corresponding-author Disclosure and Undertaking Form is in
  `ai_disclosure_2026-12-26/` at the repository root.

## Revision of 26 December 2026 (6 pages)

- The manuscript was compressed from 7 to 6 pages by tightening repeated prose
  and compacting table/figure layout. All 5 tables, Fig. 1, all 22 references,
  every reported number and the AI-use declaration remain in the PDF. Text
  font, margins and column width were not changed; table bodies use a smaller
  font, and Fig. 1 is printed at 0.56 column width.
- The same revision makes three points explicit: (a) the three seeds are
  repeated generation samples on the same 180 questions, not independent
  replications, and repeated latency/memory runs (at least five, fixed
  hardware and settings, median and IQR, claims limited to the test
  environment) have not been done; (b) memory definitions (sampled system GPU
  delta, client RSS without server weights, no process-attributed full-stack
  ceiling) and H4's unresolved status; (c) the human protocol after the
  decisions of 26 December 2026 (both coders rate all 42 DEV responses, policy
  v1.0 locked by the corresponding author before TEST, independent third
  judge for disagreements only, names recorded only after consent).
- No numerical inconsistency between Table I and Table II was found: C's
  17.8 % UAR at 68.9 % coverage in Table I is the `executed, tau* frozen` row
  of Table II; rows at 70.0 % coverage are diagnostic thresholds.
- Decisions and open items: `docs/research_decisions_2026-12-26_fa.md`.
- No preprint has been posted. The Word file was not regenerated for this
  revision; the PDF is the authoritative version.

## Verification summary

- On the 6-page source and PDF: 97/97 numeric claims in the repository checker,
  127/127 printed table cells, and the Table I citation definition agrees.
  26/26 live-scope checks and 73/73 independent raw-count/paired-bootstrap
  checks remain as recorded in the audit reports.
- 76 unit tests discovered: 74 pass, 2 skip because human labels are absent.
- The 6-page PDF was built with Tectonic: zero errors, zero overfull boxes,
  zero missing characters, all seven fonts embedded (34,855 extracted
  characters).
- The earlier 7-page Word export was opened and re-exported to PDF by Microsoft
  Word 16; all required strings, the Persian refusal and reference [22] were
  present (96.8 % token overlap against the earlier 7-page PDF).

## Not included

Human annotation sheets, sealed coordinator keys, raw logs and model weights are
not part of this bundle. TEST evaluation remains locked until two independent
coders complete DEV and the coordinator locks a written policy.
