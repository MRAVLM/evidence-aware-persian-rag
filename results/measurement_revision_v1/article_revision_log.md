# Article revision log (after the tables were produced)

Article and figure changed only after the new tables existed in this folder. Every
number below is read from a file in `results/`, never typed from memory.

Build: `paper/paper_en_ieee.tex` → `paper/paper_en_ieee.pdf`
`md5 d906499d8f1f70c15a0c32a65e5d7c4e`, 171160-byte PDF, **6 pages**, tectonic rc=0,
text sha256 `91818563f73af576cbc17e0eb22bc3754cca87fc29fefb81be888ed716baf02c` (pdftotext -enc UTF-8).
The PDF md5 changes whenever the file is rebuilt, because xdvipdfmx embeds the creation date
and /ID; the text hash is the stable identity of the content.
0 overfull boxes, 0 missing characters, Amiri-Regular 31 glyphs (the one Persian
sentence), TeX Gyre Termes 99.6 % of all characters.

## 1. Abstention definition

The paper keeps the historical *lenient* rule as its shipped detector and reports
the *strict* reading beside it in Section V-B (B 0.8963 -> 0.9556 UAR, C 0.1778
unchanged). The strict reading is a textual rule with no label read: the refusal
sentence must constitute the entire output. Section III-D says so in words and
adds that this is not human judgment; `decisions_strict_lenient.csv` records the
rule as its status, and `human_label` stays empty beside the model suggestions.

## 2. Gold chunk

`retrieval_by_definition.csv`, test, 90 answerable items:

| gold | Recall@1 | Recall@5 | MRR@5 |
|---|---|---|---|
| lexical proxy (historical) | 0.9556 | 1.0000 | 0.9713 |
| span gold (primary) | 0.7667 | 0.9889 | 0.8526 |

Text now names the half-span rule a *lexical proxy* and gives the span-gold numbers
beside it. Citation precision is stated as micro over all numeric brackets (out-of-range
counted wrong) and macro over citing answers; `citations_micro_macro.csv`.

Table I's citation column had kept the historical denominator (valid stored references
only, macro over citing answers: A 96.6, B 90.2, C 93.5), which no longer matched that
definition. The column now prints the Section IV-D micro average over all numeric
brackets against span gold, computed over 20, 34 and 12 citations per seed: A 65.7
$\pm$ 1.7, B 60.3 $\pm$ 3.3, C 60.3 $\pm$ 9.7. The two numbers quoted in Section V-E
follow the same column, and the caption names the micro denominator instead of
describing a per-answer average. `src/check_table1.py` recomputes each cell from
`citations_micro_macro.csv` and fails if the LaTeX and the definition diverge.
`src/check_tables.py` parses the printed rows of Tables I--V and compares all 119
cells with `results/recomputed.json`, `results/gate_ablation.json`,
`results/ablation/matched_coverage.csv`, `results/measurement_revision_v1/` and the
prediction metadata (`vram_per_seed`, `peak_rss_mb`); it prints PASS/FAIL per cell and
exits non-zero on any mismatch. Current run: 101/101 PASS.

## 3. Error taxonomy

`taxonomy_per_item.csv` (`after_numeric_and_span_gold` column) is the source for Figure 2
and Section V-D: one citation definition everywhere, the whole gold span, as in Table I.
The proxy column (`after_numeric_only`) is quoted once, as a sensitivity sentence: 200,
172 and 148 citation errors instead of 213, 185 and 159.

`paper/figures/fig_errors.png` was regenerated from that column by
`src/figures.py:errors()`, with the `evidence_misjudgment` bar labelled *off-target*
(the old label *misjudgment* described A's and B's errors wrongly); the archived
`reports/error_analysis.json` is no longer the source of the bars.

## 4. Gate cost

`gate_timing_before_after.csv` has no measured feature time (no stored embedding
matrices). The table row “Gate arithmetic” became “Gate replay”, C's latency is called a
*composite estimate* in the abstract, Table I caption, Table VI caption and Section V-F,
and the sentence claiming the arithmetic “was timed” is gone. H4 is no longer stated as
“neither latency nor peak memory rises”.

## 5. Ablation and bootstrap

`ablation_before_after.csv`, `matched_coverage_*.csv`, `bootstrap_estimands.json`. The
text keeps the frozen τ*=0.75 for the deployed system and describes the 0.7468 grid
argmax as the same development optimum with one more accepted answerable item.

## 6. Wording

| removed / changed | replacement | evidence |
|---|---|---|
| “refuses an answerable one once in 270” | “refuses no answerable one” | `decisions_strict_lenient.csv`: A wrong abstentions 0 |
| “chunks of at most 110 words” | “aimed at 110 words … 31 exceed that target, the longest 212” | `corpus.jsonl`: 31 chunks > 110, max 212 |
| “Only where the gate accepts everything … a gate that never abstains” | at τ=0.10 (lowest searched) it still refuses five IE items, coverage 1.00, UAR 0.941 | per-item `S` in the test predictions |
| “risk–coverage plane / curve” | “UAR–coverage operating curve” | `uar_coverage_operating_curve.csv` (with `ie_share_among_answers`) |
| “Splits are stratified by label, domain and subtype” | “balanced by domain and label rather than exactly stratified”, with the per-domain counts | `data/splits/*.jsonl` cross-tab |
| “answer terms checked absent from the corpus” | absent-term list stored for 38/90 test and 20/45 dev IE items; the rest rest on the annotator's note | `verified_absent_terms` field |
| “reproduces across runtimes”, “transfers across runtimes” | decision is a deterministic function of the frozen scores; no transfer claim | `seeded_decision_changes.csv`, replay note |
| “accuracy differences remain an upper bound” | “probably optimistic” | judge sample limits |
| “independent, larger model of a different family” | family-level record only (Claude), version/prompt/date not stored, 30 rows over 23 distinct questions, C's rows repeat A's | `reports/test_judge_validation_sample.json`, `results/acquired/judge_trace.json` |
| “26 unit tests” | 16 compatibility cases, 9 citation cases, 17 regression tests | `scripts/test_abstention_detector.py`, `tests/` |
| English refusal sentence ×2 | the Persian sentence once, one English gloss | `configs/prompts/abstention_text_system_c.txt` |
| “+0.72 … in every seed” | “+0.71 to +0.72 … 0.711, 0.722 and 0.722 by seed” | `paired_C_vs_B.csv` |

## 7. Not done

- Strict abstention metrics: no human labels.
- Measured gate-feature time: no embedding matrices.
- Dev seeds 2–3: no files.
- Re-adjudication with a masked, deduplicated sample and the second model's exact
  identity: not performed, and the identity is not recoverable from the archive.

## 8. Second review round (twelve items)

| # | item | what changed |
|---|---|---|
| 1 | hybrid policy absent | III-D says a refuse-then-answer output counts as an answer under the *lenient* rule and that the strict counts need the 19 test and 15 development labels; Limitations gains (vi) |
| 2 | two citation definitions | Figure 2, its caption and V-D now use span gold like Table I; the lexical proxy survives as one sensitivity sentence |
| 3 | draft-history sentences | removed; V-B keeps one clause on the positive class (answerable) |
| 4 | bootstrap interval | V-B prints the released paired table: $[-0.078,+0.178]$ rethresholded, $[-0.044,+0.133]$ at fixed thresholds, estimand named |
| 5 | H4 overclaim | “H4 could not be tested for the full gate”, measured parts only |
| 6 | “Table III settles it” | “Compared at equal coverage (Table III)”, duplicated sentence merged |
| 7 | “12 % between seeds” | 22, 25 and 7 items of 180 for seed pairs 1–2, 1–3 and 2–3 |
| 8 | “misjudgment” label | off-target, and the bar chart became Table~IV (3 systems $\times$ 6 types) because 7.6 pt axis type was too small; Fig.~1 was redrawn at 9 pt base so the printed type is 8.5 pt |
| 9 | conclusion said risk–coverage | UAR–coverage |
| 10 | unevidenced replay claim in VI | deleted |
| 11 | per-seed intervals | $+0.711$ $[0.60,0.81]$, $+0.722$ $[0.62,0.82]$, $+0.722$ $[0.62,0.82]$ |
| 12 | no artefact link | the conclusion points at the project repository; the repository was still empty on 2026-12-08 |
| — | abstract | replaced with the shorter version; no VRAM is attributed to the gate's own compute |

`src/verify_numbers.py` grew from 34 to 60 checks: the two paired estimands, the
per-seed C-vs-B gains and intervals, the seed-pair decision changes, and the span-gold
taxonomy counts now printed in V-D.

The fixed Persian refusal sentence did not set in reading order: XeTeX laid the run out
left to right, so the words printed in reverse sentence order. `\TeXXeTstate=1` with
`\beginR … \endR` fixes it; the build was checked against the character x-coordinates in
the PDF (rightmost word `شواهد`) and by eye on page 2.

## 9. The strict rule is stated as a rule

Section III-D now defines the strict reading in words and not only by name: strict
abstention is a textual rule, the refusal sentence must constitute the entire output,
and this is not human judgment. Limitations (vi) carries the other half---the 34 flagged
outputs await human labels, so the strict/lenient split reported here is rule-based, not
human-judged, and the suggested labels stay in `model_suggested_label` beside an empty
`human_label`. No number moved: B 0.9556, C 0.1778, paired gain $+0.7778$ in all three
seeds. The conclusion now calls the second judge an *adjudicator model*, which is what
Section IV-E already says it is (a language model, not a human annotator).

To keep the six pages, three redundant clauses went: the pooling phrase repeated from the
Table V caption, the GiB/MiB duplication in the conclusion (1477 MiB stays), and the VRAM
sentence in V-F kept its numbers while losing its second pointer at Table VI. Rebuild:
6 pages, 0 overfull boxes, 0 missing characters, md5
`d906499d8f1f70c15a0c32a65e5d7c4e`, text sha256
`91818563f73af576cbc17e0eb22bc3754cca87fc29fefb81be888ed716baf02c`.

## 10. Claim scope, and the checks that now run on every push

Three sentences changed so the paper does not sell a form the data cannot defend:
contribution (2) now reads "a transparent, model-free score over retrieval evidence ...
whose ablation shows the effect comes from relevance and lexical coverage (consistency an
unresolved margin, conflict none)", Section V-C ends with "We do not claim the three-feature
form is necessary ...", and the conclusion says what the gate adds "is an inspectable,
re-thresholdable decision rule rather than a better ranking". No number moved. Five
redundant clauses in V-C went to hold the six pages: the threshold-on-development sentence
(the table caption states it), "combining them gives the coverage component", the S=0.749
aside, the duplicate "full variant returns the consistency variant's numbers", and one
clause of the conclusion.

Structural additions: `annotation/labeling_sheet_coder1.csv` and `..._coder2.csv` (34 blind
rows each --- question and output only, `human_label` empty) with `src/cohen_kappa.py` for
agreement, kappa and the disagreement list; `.github/workflows/checks.yml`, which runs the
unit tests, `verify_numbers`, `check_tables`, `check_table1` and `cohen_kappa.py --validate`
on every push; and `CITATION.cff` for the release and its two licences. Rebuild: 6 pages,
0 overfull boxes, 0 missing characters, md5 `d906499d8f1f70c15a0c32a65e5d7c4e`, text sha256 `91818563f73af576cbc17e0eb22bc3754cca87fc29fefb81be888ed716baf02c`.

## 11. The development rows are labelled

The author confirmed the 15 development labels, so `human_label` now holds them in the
released queue and in coder 1's sheets: 4 `pure_abstain`, 9 `hybrid_answer`, 2
`answer_only`, with `annotator_id = author` and a dated note. Coder 2's sheets stay empty
on purpose: writing the same person's labels into both files would report a kappa of 1 that
measures nothing, so `cohen_kappa.py` still says "labelled by both coders: 0" until a
second coder fills the blind copies.

Limitations (vi) was corrected with the labels: it no longer says all 34 await labels, and
now says that 15 development candidates carry the author's own labels, the 19 test
candidates are unlabelled, no second coder has checked either set, and the strict/lenient
split reads no label. `status.json` records `human_labels_present: 15` and its scope.
Rebuild: 6 pages, 0 overfull boxes, 0 missing characters, md5 `d906499d8f1f70c15a0c32a65e5d7c4e`, text sha256
`91818563f73af576cbc17e0eb22bc3754cca87fc29fefb81be888ed716baf02c`.
