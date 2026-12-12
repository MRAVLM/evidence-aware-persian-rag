# Article revision log — current audit 2026-12-11; earlier entries retained as history

## Release preflight build (current; publication still conditional)

- The author requested the release wording: “The revised manuscript and supplements
  are released at https://github.com/MRAVLM/evidence-aware-persian-rag.” This sentence is
  in the new PDF; changing the wording does not itself establish a completed release.
- `paper/paper_en_ieee.pdf`: 170150 bytes, 6 pages; md5
  `327ea5d29dbae3c23e3079b1234c3d22`; file sha256
  `39a808b57444ed4e43abdd70204349213c48c899a7c6fedbe07695539605af91`;
  text sha256 `cc30b30ec3cfd7d5f06dcdd26d796f32ee993c9bc8402e57d8fa857e74a729fb`
  (Xpdf 4.06, `pdftotext -enc UTF-8`). Tectonic 0.17.0 `--only-cached`: exit 0,
  0 overfull, 0 missing character, 0 undefined reference. No layout parameters changed.
- Current evidence: `results/final_revision_2026-12-11/release_ff_v1/`. Earlier
  option-B identities and test records below remain historical and were not overwritten.
- `SUBMISSION_CHECKLIST.md` and `stage_status.csv` now carry this PDF identity. No
  `human_label` was filled. A normal fast-forward push is conditional on all requested
  gates; no force push, public-history rewrite, model execution/download or remote change
  is authorised. Subsequent bundle/index/preflight results are recorded separately.

## Author-selected option B (current; supersedes earlier build/provenance entries)

- PDF: `paper/paper_en_ieee.pdf`, 170166 bytes, 6 pages; md5
  `ae6a766423852cdeaa20881e90f67be2`; file sha256
  `e475d192ed974e71c2b79313217a29ee1b71381783494f1f797d260cf0d3ef48`;
  text sha256 `e44d9e36c2108b290dabda8f8fba662488e1915c5989da1223f9f8256406cee0`
  using Xpdf 4.06 `pdftotext -enc UTF-8`. Build: Tectonic 0.17.0, `--only-cached`,
  exit 0; 0 overfull, 0 missing character, 0 undefined reference; 9 underfull hboxes,
  1 underfull vbox and the existing Fontconfig warning. No font/margin/leading change.
- The recorded pre-edit ZIP was checked: all four target CSVs matched its entries exactly.
  A further external snapshot `option_b_before.zip` has sha256
  `34fecf99de9d081e48a5aac2259ce39de96b45f118634c84efad12d677b2f065`.
- Only `human_label` was cleared for the same 15 DEV keys in four copies: two coder-1
  sheets and `annotation/dev_all_systems_review.csv` / `dev_B_canonical_plus_extra.csv`
  in this directory. Per-file counts: 15 -> 0, total 60 cells. Binary field-range edits,
  not CSV serialization; every other byte (including notes, identifiers, model suggestions,
  mixed embedded newlines and delimiters) matches the backup. Four cell-only diffs and
  per-column byte hashes: `../final_revision_2026-12-11/option_b_v1/annotation_changes.json`.
- Limitations (vi) now states that 34 candidates await annotation and strict/lenient
  sensitivity reads no review label. README records that `ca3a7b6` filled matching model
  suggestions without verified provenance, their clearing in this uncommitted revision,
  and their non-use in paper numbers. No nonexistent follow-up commit is claimed.
- V-E adds the baseline caveat. Sources: `results/live_e2e_2026-12-11_v1/summary.json:memory`
  (baseline 3379, peak 5455, delta 2076 MiB) and `results/recomputed.json:memory.baseline`
  (seed-1 peak 3128, delta 1337, implied baseline 1791 MiB). Live/historical baseline
  ratio is about 1.89; the requested approximate 1650 would mix a peak with a multi-seed
  mean delta and is not used. Table V's historical VRAM column is not directly comparable.
- Tests: verify_numbers 97/97, check_tables 127/127, check_table1 9/9, live alignment
  30/30, unit tests 49/50 pass with the existing HUMAN_DEV_LABELS skip, fonts 7/7 embedded.
  Eight new synthetic regressions reject non-label byte/newline changes. No existing
  test was weakened; HUMAN_DEV_LABELS was unset and remains unset.
- Expected supplement failure remains 28/29 (exit 1). Its original 191-file manifest
  now flags four files: the two historically updated documents (`article_revision_log.md`,
  `stage_status.csv`) plus the two authorised DEV CSVs. 187/191 hashes agree. No historical
  reference hash is rewritten. `stage_status.csv` and old annotation status/provenance
  records remain historical and unchanged in this round, not current label counts.
- Read-only functions confirm all TEST decisions for lenient/strict textual rules are
  identical before/after clearing (3 systems x 3 seeds x 2 definitions). Human-only label
  loading changes 15 -> 0; explicit suggested-label loading still sees 34 model suggestions.
  The writer entry point of strict_lenient was not run, so historical result CSVs remain intact.
- The separate masked DEV file shares all 15 source keys with the coder sheets. Clearing
  removes prefilled-label leakage, not linkage through stable IDs/text or old notes;
  blinding is not established. No private mapping is included in new public artifacts.
- Fresh full clone of the requested URL: main `ca3a7b6ced0aae68726d44a7ef00fb698d17cfe6`,
  18 reachable commits. Private-name path filter has empty output (exit 1); personal-path
  history grep has 130 matching lines (exit 0). Verbatim raw outputs remain external,
  excluded from staging; summary/hashes are in `option_b_v1/remote_read_only_audit.json`.
- Publication is blocked: three private-key files are already tracked in unpublished local
  commits (v2 judge key; v3 dataset/judge keys). Excluding them from the new staging list
  does not remove ancestors. Current local history must not be pushed; no deletion/history
  rewrite/remote mutation was performed. The private blocker record remains local only and
  is excluded from the release index.
- Conclusion's last sentence is unchanged and the PDF uses “will be released ... upon
  acceptance”. An “are released at ...” alternative is prepared, not applied.
- No git add/commit/push/force-push, working-tree fetch/remote change, model execution or
  download occurred. Exact staging candidates and non-executed commands are recorded in
  `reports/option_b_2026-12-11.md`; private keys, backups, clones and smoke/temp/archive
  directories are excluded. Human accuracy/agreement and repeated full-stack cost:
  اندازه‌گیری نشد.

## Live-aligned build (supersedes the previous current-artifact entry)

- `paper/paper_en_ieee.pdf`: 170044 bytes, 6 pages; md5
  `fbff78b8aee597ac85a80be989a80fa9`; file sha256
  `7e40bf0020216392d34cf39022b5daae19339ffe0240ee0c1f7e57fcd95ef32c`;
  text sha256 `52c4ea849b83076c20784c92cb3a7d80673ad60a72d31c8a5118a649d1548f65`
  from Xpdf 4.06 `pdftotext -enc UTF-8`.
- Before this round, 392 files were backed up externally; backup identifier
  `persian_rag_live_alignment_20261211T182803`, ZIP SHA256
  `137eee4da3ac134d6b7b2da9b5e9e104d352023ef4ebe0b9e85b192a34758043`.
- Introduction H4/contributions, IV-C/F, V-E, Table I caption/footnote, Table V and
  Conclusion now explicitly distinguish the live 0.398 s/query single-run Ollama F16
  result from the historical 0.44 s composite. F16 refers to BGE-M3 embeddings;
  generator quantisation remains Q4_K_M. Live source is unchanged
  `results/live_e2e_2026-12-11_v1/summary.json`: mean=0.3983, GPU delta=2076.0,
  baseline=3379.0, sampled peak=5455.0, gate agreement=180/180.
- Live GPU delta is system-wide sampling, not process-attributed full-stack peak
  memory; client RSS omits Ollama CPU processes. No repeated-run or byte-identical
  HuggingFace FP32 reproduction claim is added. Table V keeps historical cells and
  adds two separate live rows: 0.398 s/query and 2076 MiB.
- Abstract is 186 whitespace-delimited words in both source and pdftotext, retaining
  all primary UAR/coverage values, 0.51 near B coverage, 0.222 versus 0.178 and live results.
- The rounding-coincidence sentence moved from V-B to the Table I footnote. Historical
  memory and retrieval wording in IV-D/F is explicitly scoped to Table I.
- The first build in this round produced 7 pages and one overfull table hbox. Text-only
  compression of repeated H4/Contributions, IV-F replay/live descriptions, Table I memory
  caveats, Table V caption, V-E accounting and Conclusion, plus shorter row labels,
  restored 6 pages with 0 overfull, 0 missing character and 0 undefined references.
  Fonts, margins and leading were unchanged. Remaining warnings: 9 underfull hboxes,
  1 underfull vbox and the existing Fontconfig configuration message.
- `python -m src.check_live_alignment --pdf-text
  results/final_revision_2026-12-11/live_alignment_v2/final_pdf.txt`: 30/30.
  `verify_numbers`: 97/97; `check_tables`: 127/127; `check_table1`: 9/9;
  unittest: 41 pass / 42 discovered, 1 skipped; fonts: 7/7 embedded. Historical
  supplement hash assertion remains 28/29 because this log and stage status are
  explicitly updated; its manifest and check were not weakened.
- Requested path redaction was logged before writes in
  `results/final_revision_2026-12-11/live_alignment_v2/path_redaction_log.json`.
  Before redaction: 105 path occurrences in 16 files, including new build/clone logs;
  after: 0 across all three requested results folders. Old/new hashes are recorded;
  measurements and annotation files are unchanged. Earlier raw text and log files
  carrying paths are now redacted copies, not byte-original records; the original
  backup remains external. Old hash assertions are preserved rather than overwritten.
- Limitations and all annotation cells remain unchanged pending the author's decision.
  `reports/dev_label_options_pending.md` contains two alternatives, neither applied.
- A fresh full read-only clone has HEAD `ca3a7b6ced0aae68726d44a7ef00fb698d17cfe6`.
  All 18 reachable commits were checked: no file paths named `find_problems.py` or
  `research_info_form.md`; content grep has 16 textual mentions, not zero. This says
  nothing about unadvertised/deleted refs or third-party copies. No commit/push was run.
- Raw evidence and current excerpt files: `results/final_revision_2026-12-11/live_alignment_v2/`.

## Current artifact (supersedes identities and annotation-provenance claims below)

- `paper/paper_en_ieee.pdf`: 169996 bytes, 6 pages;
  md5 `9d210366d0de2b7adbdb8c7d2cee843f`;
  file sha256 `ee86fe5437a076ba52d98ff6d1092270e96feee62b56772218a7b777956d468d`;
  text sha256 `258be9b73100588112869a5102427a1d42624149a11ab6f3706f74a6511ba871`.
- Text identity uses installed Xpdf 4.06 `pdftotext -enc UTF-8`. Git's Xpdf 4.00 emits
  invalid UTF-8 surrogate encodings for mathematical supplementary characters; its hashes
  are retained only as extractor-specific historical measurements.
- Before editing: local backup ZIP and 321-file manifest at
  `<ROOT>\AppData\Local\Temp\opencode\persian_rag_final_audit_20261211T160543/`.
  Initial PDF: 169676 bytes, md5 `53999c49553f7031708bce0688fc5f1b`, text sha256
  `a49ab26cfac111d2e1111b5ed1e0f3d5184d272ddac10cc19e3d1c5d64b938fc` (4.06).
  Rebuilding the untouched initial source gave byte-identical extracted text. The reviewer's
  168533-byte PDF is `.tmpbuild/review_build_2026-12-10_v1/paper_en_ieee.pdf`,
  md5 `8434ec90f7598eca5b3b18948f8df4b2`; its four reported fingerprints match.
- V-C: "five IE refusals ... UAR 0.941" now states 84/90, 85/90, 85/90 IE answers
  (6/5/5 refusals), coverage 1.000, mean 254/270 = 0.9407407407407408. The gate blocks
  five per seed; seed 1 additionally inherits A's `it2_028` refusal. No rate was guessed.
- V-B: 19 canonical-plus-content outputs confirmed. Of 24 strict/lenient decision changes,
  canonical contributes 13 IE + 6 answerable and noncanonical contributes 3 IE + 2
  answerable (4 fuzzy + 1 lenient). Thus UAR adds 16/270 and coverage adds 8/270.
- Table I: raw citation recomputation agrees with `citations_micro_macro.csv`.
  B mean micro = 0.6027988215488216, C = 0.6027676027676028; both round to 0.6028,
  not exact equality. Pooled micro values differ (0.6039603960396039 vs
  0.6111111111111112). All 234 accepted C answers equal A's bytes, not B's.
- Abstract/Conclusion add diagnostic C UAR 0.51 at the grid point nearest B's coverage,
  achieved coverage 0.9555555555555556. B's mean itself is 0.9592592592592593;
  this is a nearest-grid comparison, not exact matched coverage or a tuned deployment claim.
- CPU archive: TEST, seed 1, n=180 (90/90), 55 IE and 62 answerable answers;
  UAR 0.6111111111111112, coverage 0.6888888888888889. Ordered questions/labels and
  template hash agree with GPU TEST. Descriptive GPU-mean minus CPU-seed-1 UAR is
  28.51851851851851 percentage points; runtime/quantisation/seed effects are not identified.
  CPU seed 2 is partial: 72/176 common decisions change.
- III-D explicitly defines strict abstention as a textual rule, not human judgment.
  IV-E drops legacy Claude agreement/κ; version/prompt/date unavailable, not used for any claim.
  "B-minus-C IE gains" becomes "C's UAR reduction relative to B".
- Existing annotation files were not edited or authenticated: 15 DEV `human_label` cells
  are nonempty and match suggestions, while 19 TEST cells are empty. Therefore Limitations
  uses "no verified human labels exist yet" and discloses those existing cells; it does not
  assert the literal, contradicted file-state claim that every `human_label` cell is empty.
- Table IV counts unchanged: 500+40=540, 458+82=540, 297+243=540; caption checked.
  Table I's cost pointer is corrected from V-F (Limitations) to V-E (Latency and Memory).
- Read-only `git ls-remote` returned remote HEAD/main
  `ca3a7b6ced0aae68726d44a7ef00fb698d17cfe6`; the existing local object lacks the review
  and live-run supplements. Conclusion uses "will be released ... upon acceptance".
- Tectonic `--only-cached --keep-logs`: exit 0, 6 pages, 0 overfull boxes,
  0 missing characters, 0 undefined references. 7 underfull hboxes, 1 underfull vbox,
  and a Fontconfig configuration warning remain. No font/margin/leading changes; no
  seven-page build occurred and no pagination-driven compression was required.
- Raw final checks: verify_numbers 97/97; check_tables 125/125; check_table1 9/9;
  unittest 37 pass / 38 discovered, 1 skipped; these commands exit 0. Supplement is
  28/29, exit 1: its historical hash assertion detects this log and `stage_status.csv`
  updated as requested (189/191 historical entries unchanged). The archived manifest
  was not rewritten and the hash check was not weakened.
  Font streams: 7/7 embedded; Termes 29120/29191 characters (99.8%); Amiri 31 glyphs.
  Forbidden PDF pattern: 0 matches. 118/118 protected pre-existing input files unchanged.
- Evidence: `results/final_revision_2026-12-11/` contains command outputs, identities,
  before/source rebuild comparison, full disk-search scope/errors, PDF inventory and excerpts.
  No model calls/downloads, fetch, push or remote mutation were made in this audit.

## Historical entries below — not the current PDF or annotation-provenance record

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
