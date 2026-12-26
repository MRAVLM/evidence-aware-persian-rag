# Audit, reconciliation and CI report

Date: 26 December 2026

## 1. Status and access

- Repository: `https://github.com/MRAVLM/evidence-aware-persian-rag`.
- Local checkout: branch `freebuff/39f61d71ffc55c0c7d36854e`, base commit `ed2d6a9eb68386ae1b01e66ada47c020472d8712`.
- Local shell: read/write access confirmed.
- Repository read access: confirmed with `git ls-remote`.
- GitHub write access: branch updates were pushed from this environment with authenticated `gh` credentials; no token or credential is stored in the repository or logs. Branch `freebuff/39f61d71ffc55c0c7d36854e` includes commits `b3d9557`, `cfe15d7`, `411a10c`, `184b6a850a5d7d9046770cffa25df795f441d686`, `ec4b4d6390e38c3a291ff14c7ad42d502ba538c4` and `1bcb7fc97fd6825d6007f5f30f4f0cf8dadb7e81`.
- GitHub Actions administration and branch protection: not available.
- Final manuscript: `paper/evidence-aware-persian-rag/evidence-aware-persian-rag-revised.tex`.
- Release bundle: `paper/evidence-aware-persian-rag/`, added at commit `669953e7cca0a2b5deeb67c3368d01aa85061db2`; its README records base commit `9e7a96c0b305c26fab7269b63651df93b7ff9cf1`.
- Historical manuscript: `paper/paper_en_ieee.tex`. It is not the final manuscript and was kept unchanged.
- This report is not a submission-readiness claim. The mean archived gate score \(S\) remains an author decision.

## 2. Versions and key hashes

A full working-tree manifest is in `paper/evidence-aware-persian-rag/reports/baseline_manifest_2026-12-25.json`.
Full log hashes are listed in `paper/evidence-aware-persian-rag/check_logs/SHA256SUMS`.
This report's own SHA256 is recorded in the manifest and the delivery message; a file cannot contain its own hash.

| File | SHA256 | Role |
|---|---|---|
| `paper/evidence-aware-persian-rag/evidence-aware-persian-rag-revised.tex` | `2b0cc266bdb39b2305e1705ecdea07cbd5c725ef160ac72046e66820b21a4ff1` | final revised source |
| `paper/evidence-aware-persian-rag/evidence-aware-persian-rag-revised.pdf` | `0bb29bded3787f9e684ce1bb5fcae2a46869fe6b3d7a1f016f0473fc8c8896d9` | release PDF, 7 pages, Tectonic 0.17.0 |
| `paper/evidence-aware-persian-rag/evidence-aware-persian-rag-revised.log` | `b181ca6840521f5b64c0cb00cff76fde91987d22b9edc364405d95b3cfaa60db` | Tectonic TeX log for the release PDF |
| `paper/evidence-aware-persian-rag/evidence-aware-persian-rag.tex` | `fd916a6dec2fc851acc4c11061e5271938a26febede25ca440c325fa1c7e6314` | bundle source before revision |
| `paper/evidence-aware-persian-rag/evidence-aware-persian-rag.pdf` | `8eaa8efb4e3e08f2ddd11177ee02ea09100d0d644691c2c735c62f62906e6ab0` | bundle PDF before revision |
| `paper/evidence-aware-persian-rag/refs.bib` | `3756070f28e5a235a3d6d5cb8a86c804e4767207c55060cf48233a7c92cbbf5f` | bibliography |
| `data/splits/dev.jsonl` | `31c9f44881336e60ea4d38cee8029ac2b489e6134051dcf59ca1537d5a23619c` | authoritative development split |
| `data/splits/test.jsonl` | `6c72f43fbe92b426231ca605f289214115242ea5b9cedb90cf5ff8634e67b942` | test split |
| `data/splits/split_summary.json` | `8d0c0e55a54c6521872f858a67dc0345ae4a32ec223cebb8f1a48a93c8262553` | regenerated derived summary |
| `data/processed/dataset_summary.json` | `f9f2a8a4f716a0977f0f195fd38392f8e64d46a0c59cbeffe0774dde9a9f5a51` | construction totals |
| `configs/config.yaml` | `d7ea06925ee4c2b11329ad3da44dfdc79e18c137afe671659734dca248adcca7` | configuration; comments clarified |
| `requirements.txt` | `2e665f4f55fb46704d53ef4f0f03d696073993fb8c23300bd598f1bf27730b3f` | pinned check dependencies |
| `.github/workflows/checks.yml` | `c3081a859710a0f5e32dd58bb74e6025566484202933b827b5f33c01624e468a` | CI workflow with PDF hash comparison and artifact metadata |
| `src/check_split_summary.py` | `07ca76c3f6b87a4956ff9f7c15f56fa96d80d8abdce9012213b4945eff63da02` | independent split-summary recalculation check |
| `src/check_tables.py` | `fc0aef789771763bb6fb5b15618df879abb3921f29bb9c88305c41d04cd0bf76` | manuscript-parameterized table check |
| `src/check_table1.py` | `0cd9d937f9cac36b5c945d7d2c8bc2cf23d1fc35585c96ebbd2df3e3383d17ee` | manuscript-parameterized citation check |
| `src/check_live_alignment.py` | `033ffd43e81155378f88e3286fb13ac61d0c36c5ba02541fb86da0f1d116f640` | manuscript-parameterized live-scope check |
| `src/reconciliation_checks.py` | `ad71c86d24ee65a578c3b85c983c6df47645d2ad0c86028c14a6f22040fa8753` | reconciliation and mean-S marker checks |
| `README.md` | `ddb18c3761b1759728edebb16cdcfe955b4e577c1056386d770597b1c943c1ff` | local commands and CI instructions |
| `paper/evidence-aware-persian-rag/README.md` | `263c98f8d7a6d02aabe721ae72914acd9eb11a0601659d89589b18f208f8119f` | bundle README, CI notes and split-check scope |

The old `results/measurement_revision_v1/preservation_manifest.json` records the pre-correction hash `f0a961e9906adb9a295c094cee3ef8011358030fba4e044c5c925d9aa31c7fd2` for `split_summary.json`. That hash is kept as history.

## 3. Audit table

| Claim or inconsistency | Manuscript value | Source file and field | Source revision / hash | Recomputed or checked value | Exact command | Result | Status |
|---|---|---|---|---|---|---|---|
| Test size | 180 questions, 90 answerable and 90 IE | `data/splits/test.jsonl`; `domain`, `label` | `6c72f43f...` | 180 rows: education 30/31, IT 30/31, `org` 30/28 | `/tmp/review-venv/bin/python -m src.reconciliation_checks --tex paper/evidence-aware-persian-rag/evidence-aware-persian-rag-revised.tex` | 180 rows; all strata match summary | verified |
| Development split counts | development 15 answerable; 14–17 IE | `data/splits/dev.jsonl`; `domain`, `label` | `31c9f448...` | 90 rows: education 15/14, IT 15/14, `org` 15/17 | same reconciliation command | matches regenerated summary | verified |
| Split summary regeneration | not printed | `data/splits/split_summary.json`; all fields | `8d0c0e55...` | independently recalculated from raw DEV/TEST JSONL rows and `dataset_summary.json` totals without importing generator code | `python src/check_split_summary.py` | exit 0; 1-count mutation exits 1 | verified in CI step |
| Mean archived gate score \(S\) | 0.676 refused answerable, 0.856 passed answerable, 0.555 IE | `results/predictions/evidence_aware_test_seed{1,2,3}.jsonl`; `gate.S`, `gate.passed`, `label` | seeds 1–3; all three files | 0.652746 (`n=28`), 0.860200 (`n=62`), 0.541836 (`n=90`), same in every seed | same reconciliation command | submitted values cannot be rebuilt from released item scores | author input required |
| Mean-\(S\) marker placement | one sentence, visible marker | revised TeX lines 235–236 | `2b0cc266...` | one `[SOURCE CONFLICT --- AUTHOR INPUT NEEDED: ...]` marker; all six old and recomputed values occur only inside it | same reconciliation command | 3 extra marker checks pass | verified until author decision |
| Printed table cells | 5 tables in revised source | revised TeX | `2b0cc266...` | 127 checks | `/tmp/review-venv/bin/python src/check_tables.py --tex paper/evidence-aware-persian-rag/evidence-aware-persian-rag-revised.tex` | 127/127 pass | verified |
| Table I citation precision | 65.7/60.3/60.3 percent | `results/measurement_revision_v1/citations_micro_macro.csv`; `correct_citations`, `total_citations` | `9d27a034...` | 65.7/60.3/60.3; 9 checks | `/tmp/review-venv/bin/python src/check_table1.py --tex paper/evidence-aware-persian-rag/evidence-aware-persian-rag-revised.tex` | 9/9 pass | verified |
| Headline numbers | 0.996/0.896/0.178 UAR; 1.000/0.959/0.689 coverage | `results/recomputed.json`; `aggregate.*` | `fc95dc79...` | 97 checks | `/tmp/review-venv/bin/python src/verify_numbers.py` | 97/97 pass | verified |
| H2 paired bootstrap | reduction 0.100, 95% interval in each seed | `results/predictions/{baseline,prompted}_test_seed{1,2,3}.jsonl`; `is_abstention`, `label` | six prediction files | seed 1 [0.033,0.167]; seeds 2–3 [0.044,0.167] | same reconciliation command | revised source prints [0.03,0.17] and [0.04,0.17] | verified |
| IE-subtype residual UAR | 0.111 missing fact, 0.037 out of corpus, 0.407 partial coverage | `results/predictions/evidence_aware_test_seed{1,2,3}.jsonl`; `ie_subtype`, `gate.passed` | seeds 1–3 | 12/108, 3/81, 33/81 | same reconciliation command | matches printed values | verified |
| Live top-five agreement | 176/180 sets, 165/180 ordered, 180/180 top-1 in top-5 | `results/live_e2e_2026-12-11_v1/predictions.jsonl`; archived test predictions | live summary and prediction files | 176, 165, 180 of 180 | same reconciliation command | matches | verified |
| Live and historical latency scope | 0.398 s summed live stages; 0.44 s historical composite | `results/live_e2e_2026-12-11_v1/summary.json`; TeX sections | summary `0ffc86ff...` | 26 source checks; 30 source-plus-PDF checks | `python -m src.check_live_alignment --tex ... --pdf-text ...` | 26/26 source; 30/30 with PDF | verified |
| Unit-test count | 76 tests | `tests/` | working tree | 76 discovered, 74 pass, 2 skip | `/tmp/review-venv/bin/python -m unittest discover -s tests -v` | OK (skipped=2) | verified |
| Human evaluation | no labels, identities, agreement or locked policy | `annotation/`, `results/review_revision_2026-12-10_v3/human_review/` | current tree | empty human labels; structure valid | `python src/cohen_kappa.py --validate` | structure passes; no agreement computed | author input required |
| Model settings | Qwen2.5-1.5B-Instruct Q4_K_M; context 4096; temperature 0.3; top-p 0.9; top-k 40; repeat penalty 1.1; 130 tokens; seeds 1–3 | `configs/config.yaml`; `generation`, `models.generator` | `d7ea0692...` | all printed settings match | logged config check | 8/8 phrase checks pass | verified |
| Gate defaults versus deployed values | deployed weights 0.8/0.2/0.0; \(\tau^\*=0.75\) | `configs/config.yaml`; `results/measurement_revision_v1/ablation_dev_lock.json`; `results/gate_ablation.json` | config and locked result files | config holds pre-specified defaults 0.5/0.3/0.2 and 0.5; deployed values are 0.8/0.2/0.0 and 0.75 | logged config check | comments clarified; no method change | explained |
| CPU archive comparison | UAR 0.611 and related counts | `results/_archive_cpu_llamacpp/` | absent from current checkout | not reproducible | file absence check | not run | author input required |
| Human / venue / AI-use decisions | no approved detector or disclosure policy | author and venue inputs | not supplied | not run | none | not run | author input required |

## 4. Why `check_tables.py` reports 127 cells while README said 119

Commit history supports the conclusion that the README line was stale:

- At commit `5d841a63c3a2d33884ade17a979053b766f0eb57`, `src/check_tables.py` and README described 119 cells.
- Commit `9e7a96c0b305c26fab7269b63651df93b7ff9cf1` added eight checks: two live Table V rows, three Table IV caption counts, and three Table IV row-plus-unflagged totals equal to 540. An old C-VRAM check was replaced in place, so the net change is 119 + 8 = 127.
- `SUBMISSION_CHECKLIST.md` and the article revision log at HEAD report 127/127. The README line still said 119. The root README command comment was updated in this audit to 127.
- Exact version tested: `src/check_tables.py` last changed at `9e7a96c`, run on base HEAD `ed2d6a9`. The script now defaults to the revised bundle source and prints the input path and SHA256. Legacy compatibility was also tested with `--tex paper/paper_en_ieee.tex`; both 127/127 runs pass.

## 5. Mean gate-score \(S\): exact decision needed

Formula used per seed and group: mean of the stored `gate.S` values, where `evidence_aware_test_seed{1,2,3}.jsonl` has one row per test question.

- refused answerable: `label == "answerable"` and `gate.passed == false`; `n=28` per seed; mean `0.652746`.
- passed answerable: `label == "answerable"` and `gate.passed == true`; `n=62` per seed; mean `0.860200`.
- insufficient evidence: `label == "insufficient_evidence"`; `n=90` per seed; mean `0.541836`.

These are per-seed means. The values are identical in seeds 1, 2 and 3. A pooled mean across seeds gives the same values because each seed has the same group sizes.

The manuscript values 0.676, 0.856 and 0.555 first appear in commit `27c18a8` in an earlier manuscript source. The released prediction files and current formula produce the other values. No released aggregate file stores the 0.676/0.856/0.555 calculation. The author must choose one of these options:

1. confirm that the statistic is the mean of stored `gate.S` over the released test predictions, which gives 0.652746/0.860200/0.541836; or
2. identify the exact earlier item set, score file or aggregation rule that gives 0.676/0.856/0.555.

Marker audit:

- The revised manuscript has exactly one `Mean archived $S$` sentence.
- The abstract does not report \(S\). No table or other section reports \(S\).
- Exactly one visible `[SOURCE CONFLICT --- AUTHOR INPUT NEEDED: ...]` marker is present.
- The three submitted values and the three recomputed values occur only inside that marker. No conflicting value is presented as verified.
- The historical `paper/paper_en_ieee.tex` still contains the old sentence. It is a separate earlier manuscript, not the revised target.
- The CI author-input gate exits nonzero while the marker remains.

## 6. Development split reconciliation and deterministic regeneration

`data/splits/dev.jsonl` contains 90 rows and is the file consumed by the development-lock records. Its SHA256 matches:

- `results/measurement_revision_v1/preservation_manifest.json` (`data/splits/dev.jsonl`),
- `results/measurement_revision_v1/ablation_dev_lock.json` (`dev_split_sha256`),
- the review-revision development locks.

`data/splits/split_summary.json` originally described the development split as 8/9, 8/9 and 9/8 for answerable/IE. Those numbers sum to 51, not 90. The summary file was a derived description, not a locked source of truth.

`src/check_split_summary.py` now regenerates the entire summary from authoritative released inputs:

- `dev.jsonl` and `test.jsonl`: row counts, IDs, split labels and all DEV/TEST stratum counts;
- `data/processed/dataset_summary.json`: selection seed 42 and the 300-question construction totals;
- error-analysis counts: construction total per stratum minus DEV minus TEST.

Independent recalculation: `src/check_split_summary.py` imports only Python standard-library modules and reads the raw released files directly. It does not import or call any script or helper that produced the checked-in `split_summary.json`. Expected counts come from counting `(domain, label)` rows in `dev.jsonl` and `test.jsonl`, and from the archival totals in `dataset_summary.json`; error-analysis counts are total minus DEV minus TEST. The script prints this independence statement on every run, and CI run `51988831743` printed the statement and passed the step.

The check compares the entire JSON object with the checked-in summary and exits 1 on any difference. Local result: exit 0, 6 strata and 270 released rows match. Negative drift test: changing one development count from 17 to 16 gives exit 1 and reports regenerated 17 versus checked 16. Exact logs:

- pass: `paper/evidence-aware-persian-rag/check_logs/split_summary_check.log`
- drift: `paper/evidence-aware-persian-rag/check_logs/split_summary_drift_test.log`

The corrected summary hash is `8d0c0e55a54c6521872f858a67dc0345ae4a32ec223cebb8f1a48a93c8262553`. The old summary hash remains historical evidence only.

## 7. Other consistency findings

- The manuscript's 300-question construction total, 150/150 label totals and 100 questions per domain match `data/processed/dataset_summary.json`.
- The corpus counts 304 articles, 8,863 chunks and 845,029 words match `data/processed/corpus_summary.json`.
- Generator settings and seeds in the manuscript match `configs/config.yaml`.
- The historical deployed gate uses weights 0.8/0.2/0.0 and \(\tau^\*=0.75\), from the development lock. `configs/config.yaml` stores the original pre-specified defaults 0.5/0.3/0.2 and \(\tau=0.5\), used for live-fit tie-breaking. The comments now distinguish these values; the values and method did not change.
- The H2 interval text uses the seed-specific bounds. No other manuscript numeric token was removed.
- The manuscript keeps the diagnostic test-set analyses labelled as diagnostic. No threshold was changed in this audit.

## 8. Validation suite, build logs and visual review

Runtime: `/tmp/review-venv`, Python 3.12.3, numpy 2.4.3, PyYAML 6.0.3, pypdf 6.20.0, pdfminer.six 20260107, PyMuPDF 1.28.7 for page rendering. Logs: `paper/evidence-aware-persian-rag/check_logs/`.

| Check | Input | Command | Result | Log |
|---|---|---|---|---|
| Unit tests | working tree | `/tmp/review-venv/bin/python -m unittest discover -s tests -v` | 76 tests, OK, 2 skip | `unit_tests.log` |
| Headline numbers | results/ and reports/ | `/tmp/review-venv/bin/python src/verify_numbers.py` | 97/97 pass | `verify_numbers.log` |
| Revised table cells | revised TeX `2b0cc266...` | `/tmp/review-venv/bin/python src/check_tables.py --tex paper/evidence-aware-persian-rag/evidence-aware-persian-rag-revised.tex` | 127/127 pass | `check_tables_revised.log` |
| Revised Table I | revised TeX | `/tmp/review-venv/bin/python src/check_table1.py --tex paper/evidence-aware-persian-rag/evidence-aware-persian-rag-revised.tex` | 9/9 pass | `check_table1_revised.log` |
| Legacy table cells | `paper/paper_en_ieee.tex` | `/tmp/review-venv/bin/python src/check_tables.py --tex paper/paper_en_ieee.tex` | 127/127 pass | `check_tables_legacy.log` |
| Legacy Table I | legacy TeX | `/tmp/review-venv/bin/python src/check_table1.py --tex paper/paper_en_ieee.tex` | 9/9 pass | `check_table1_legacy.log` |
| Live-scope source | revised TeX | `/tmp/review-venv/bin/python -m src.check_live_alignment --tex paper/evidence-aware-persian-rag/evidence-aware-persian-rag-revised.tex` | 26/26 pass | `live_alignment_source.log` |
| Live-scope with PDF text | release PDF | same command with `--pdf-text /tmp/revised_pdf.txt` | 30/30 pass | `pdf_text_alignment.log` |
| PDF fonts | release PDF | `/tmp/review-venv/bin/python src/audit_pdf_fonts.py paper/evidence-aware-persian-rag/evidence-aware-persian-rag-revised.pdf` | 7/7 embedded; 7 pages | `pdf_fonts.log` |
| Split summary regeneration | locked splits and summary | `/tmp/review-venv/bin/python src/check_split_summary.py` | exit 0; full object matches | `split_summary_check.log` |
| Split summary drift test | one-count mutated copy | `python src/check_split_summary.py --summary C:/Users/amir/AppData/Local/Temp/split_summary_drift.json` | exit 1 as intended; reports `17` versus `16` | `split_summary_drift_test.log` |
| CI PDF hash comparison | CI run 51988831743 | workflow step `Compare CI-built PDF SHA256 with committed release PDF` | committed and CI-built both `0bb29bde...`, 176,870 bytes; byte-identical | `ci_run_51988831743.log` |
| CI artifact download verification | downloaded artifact | `gh run download 51988831743 ... -n revised-manuscript-pdf` | extracted PDF hash `0bb29bde...` matches release PDF | `ci_run_51988831743.log` |
| Annotation structure | `annotation/*.csv` | `/tmp/review-venv/bin/python src/cohen_kappa.py --validate` | structure passes; no human agreement claimed | `cohen_kappa_validate.log` |
| Reconciliation | revised TeX and results | `/tmp/review-venv/bin/python -m src.reconciliation_checks --tex ...` | 47/47 deterministic checks pass; mean-S author input reported | `reconciliation.log` |
| Author-input gate | revised TeX | same command with `--enforce-author-decisions` | exit 1 as intended; mean-S decision open | `reconciliation_author_gate.log` |
| Config defaults | config and lock files | logged config check | defaults and deployed values distinguished | `config_vs_results.log` |
| Model settings | config and revised TeX | logged model-settings check | 8/8 phrase checks pass | `model_settings.log` |
| Workflow syntax | `.github/workflows/checks.yml` | PyYAML load | jobs `numbers`, `latex`; permission `contents: read`; Tectonic step | `workflow_yaml.log` |
| Whitespace | working tree | `git diff --check` | exit 0 | `git_diff_check.log` |

Build and release artifact:

- Release engine: Tectonic 0.17.0 (XeTeX). Local and CI use the same binary version and official Linux musl archive, SHA256 `8533d07f9ccbd7a65824b9e0459041bca34af1eb33daba48f59215593753a3b7`.
- Build environment: `SOURCE_DATE_EPOCH=1798243200`.
- Command: `SOURCE_DATE_EPOCH=1798243200 /tmp/tectonic-bin/tectonic --keep-logs --outdir /tmp/texbuild evidence-aware-persian-rag-revised.tex`.
- Result: exit 0; 7 pages; PDF SHA256 `0bb29bded3787f9e684ce1bb5fcae2a46869fe6b3d7a1f016f0473fc8c8896d9`.
- Determinism: two clean local builds with the same engine, source and epoch produced byte-identical PDFs.
- CI hash comparison: run `51988831743` built the same source with the same engine and epoch. It printed committed SHA256 `0bb29bded3787f9e684ce1bb5fcae2a46869fe6b3d7a1f016f0473fc8c8896d9` (176,870 bytes) and CI-built SHA256 `0bb29bded3787f9e684ce1bb5fcae2a46869fe6b3d7a1f016f0473fc8c8896d9` (176,870 bytes), and `RESULT: CI-built PDF is byte-identical to the committed release PDF`.
- Release artifact: `paper/evidence-aware-persian-rag/evidence-aware-persian-rag-revised.pdf`. The CI artifact `revised-manuscript-pdf` is built from the same source, engine and epoch, and its extracted PDF is byte-identical to the committed release PDF.
- Warnings: 7 underfull boxes, 0 overfull boxes, font-shape substitution warnings. The PDF contains 7 unique fonts and all are embedded.
- PDF text check: abstract 234 words; forbidden draft strings absent; 30/30 live-scope checks pass.
- Raw build log: `paper/evidence-aware-persian-rag/evidence-aware-persian-rag-revised.log`; command log: `check_logs/tectonic_compile.log`.

Visual page review:

- Method: rendered all 7 pages with PyMuPDF 1.28.7 at 130 dpi and inspected each page image.
- Page 1: title, author block, abstract, index terms and both columns are clear; no clipping.
- Page 2: section headings, two-column text and equation (1) fit inside the columns; no overlap.
- Page 3: headings and paragraphs fit; no clipped lines.
- Page 4: paragraph flow and section headings fit; no overlap.
- Page 5: Tables I–III, Fig. 1 and surrounding text fit; table rules and caption are inside the page; no overlap.
- Page 6: Table IV, Table V and the visible mean-\(S\) conflict marker are readable; no clipping. The marker wraps across lines as intended.
- Page 7: conclusion and references are complete within both columns; no cut-off references.
- Finding: no visible layout defect. Underfull warnings did not create visible overlap, clipping or unreadable text.

Not run:

- AI-text detection: no authorized detector is available (Section 11).
- Model inference or downloads: not run.
- Human annotation: not run.

## 9. GitHub Actions CI

Workflow: `.github/workflows/checks.yml`.

- Triggers: `push`, `pull_request`, `workflow_dispatch`.
- Permissions: `contents: read`.
- Runner: Ubuntu 24.04. Python: 3.12.3, with packages from pinned `requirements.txt`.
- `numbers` job: unit tests, headline numbers, revised table and Table I checks, legacy compatibility checks, live-scope source check, annotation structure, split-summary regeneration check, reconciliation, and the author-input gate. The final step exits 1 while mean \(S\) is unresolved.
- `latex` job: Tectonic 0.17.0 with pinned archive checksum and `SOURCE_DATE_EPOCH=1798243200`; PDF text alignment; artifact upload of the PDF and TeX log.
- CI does not run model inference or download model weights. It does not perform visual inspection or create human labels.
- Skips: two unit tests skip with an explicit reason (missing human labels and missing external CPU archive). Other missing required files cause errors.

Code run: [run 51988831743](https://github.com/MRAVLM/evidence-aware-persian-rag/actions/runs/51988831743) on commit `1bcb7fc97fd6825d6007f5f30f4f0cf8dadb7e81`.

- Overall status: completed with failure. This is not a green, complete or submission-ready run. It fails for the explicit reason that the mean-\(S\) author-input gate remains unresolved.
- `latex` job: success. Steps passed: Tectonic 0.17.0 install, committed PDF hash recording, Tectonic compile with `SOURCE_DATE_EPOCH=1798243200`, PDF hash comparison, `pdftotext`, live-scope PDF text check, artifact upload, and artifact metadata printing.
- PDF hash comparison: committed release PDF SHA256 `0bb29bded3787f9e684ce1bb5fcae2a46869fe6b3d7a1f016f0473fc8c8896d9` (176,870 bytes); CI-built PDF SHA256 `0bb29bded3787f9e684ce1bb5fcae2a46869fe6b3d7a1f016f0473fc8c8896d9` (176,870 bytes); `RESULT: CI-built PDF is byte-identical to the committed release PDF`.
- `numbers` job: completed with failure. Unit tests, 97/97 number checks, 127/127 revised table cells, revised Table I, both legacy checks, source live-scope, annotation structure, split-summary regeneration (with the independence line), and 47/47 reconciliation checks all passed. The only failed step is `Author-input gate (expected to fail while mean-S is unresolved)`.
- The split-summary regeneration step passed on the runner and printed the independent recalculation line, so CI fails on drift in the checked-in summary.
- Artifact: `revised-manuscript-pdf`, artifact id `17927646921`, zip size 176,742 bytes, digest `sha256:be4950f3d1368cf6358a238a6ddd33a7460998dea7b17da391129ec508e43fad`, created `2026-12-26T18:20:29Z`, expired false. Artifact URL: `https://github.com/MRAVLM/evidence-aware-persian-rag/actions/runs/51988831743/artifacts/17927646921`. API zip URL: `https://api.github.com/repos/MRAVLM/evidence-aware-persian-rag/actions/artifacts/17927646921/zip`.
- Artifact verification: `gh run download 51988831743 -R MRAVLM/evidence-aware-persian-rag -n revised-manuscript-pdf -D /tmp/ci-art-new` downloaded the artifact. The extracted PDF is 176,870 bytes with SHA256 `0bb29bded3787f9e684ce1bb5fcae2a46869fe6b3d7a1f016f0473fc8c8896d9`, and the extracted TeX log is 33,661 bytes with SHA256 `b181ca6840521f5b64c0cb00cff76fde91987d22b9edc364405d95b3cfaa60db`.
- Exact CI output and metadata are in `paper/evidence-aware-persian-rag/check_logs/ci_run_51988831743.log`. The workflow prints the build hash and artifact metadata in the log even when the artifact cannot be downloaded.
- The committed PDF is the release artifact. CI rebuilt it with the same Tectonic 0.17.0 engine, source and epoch, and the CI artifact PDF is byte-identical to it. The zip `size_in_bytes` of 176,742 is the compressed artifact size, not the PDF size.

Required branch-protection settings for an administrator (not configured by this audit):

- Require the `numbers` job and the `latex` job on the default branch.
- Keep the author-input gate required until the mean-\(S\) decision is recorded.
- Because the `numbers` job will fail while the gate is unresolved, a required `numbers` status check will block merges. This is intentional: merges must remain blocked until the author resolves \(S\).

This code-and-workflow run verifies the new split check, reconciliation marker checks, Tectonic build, PDF hash comparison and artifact metadata printing. A later report-and-log commit triggers the same workflow.

## 10. Unresolved items

1. **Mean archived gate score \(S\)** — author must confirm whether 0.676/0.856/0.555 or 0.652746/0.860200/0.541836 is intended, or supply the exact earlier calculation. The marker stays until then.
2. **Human evaluation** — no complete labels, annotator identities, agreement statistics or locked annotation policy. Two independent coders and a written policy are required.
3. **AI-use disclosure and venue policy** — author must provide the accurate disclosure and target-venue requirement.
4. **CPU prediction archive** — absent; CPU comparison numbers cannot be verified.
5. **Pilot archive** — raw pilot predictions are absent; some pilot numbers cannot be verified.
6. **Corpus provenance** — no Wikipedia revision IDs or download dates, so exact source text cannot be reproduced.
7. **External bibliographic metadata** — keys and references resolve mechanically; publisher metadata and DOIs were not independently re-verified.
8. **Venue and length** — the revised PDF is 7 pages; the target page limit and declarations need author checking.
9. **CI and branch protection** — the workflow is installed; administrator branch-protection settings remain unconfigured.
10. **Post-author-gate rerun** — after the author resolves the remaining items, rerun CI and require a passing `numbers` and `latex` result before submission.

## 11. AI-detection note

AI detection was not performed. No authorized detector was available. No score is reported. No text was rewritten to evade detection or to change a detector score. Edits were made for consistency, accuracy and reproducibility only.

## 12. Completion statement

The mean-\(S\) marker audit, deterministic split-summary check with independent recalculation, Tectonic engine alignment, release PDF rebuild, page-image visual review, CI PDF hash comparison, artifact download verification, CI documentation and full artifact hashes are complete to the extent supported by the available files. CI is not green: run `51988831743` fails only at the intended author-input gate while the required `numbers` check remains blocked. The project is not green, complete or submission-ready because the mean-\(S\) conflict and other author-only decisions remain open. AI detection remains not performed.
