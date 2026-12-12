# Submission checklist — release preflight, 2026-12-11

## Current staged-byte audit — 2026-12-12 (supersedes earlier hash-state counts below)

- Historical index inventory: **76 exact + 2 redaction + 101 line-ending-only +
  7 redaction+line-ending + 2 authorized cell edit + 2 updated ledger +
  1 excluded by design + 0 unresolved = 191/191 classified**.
- Proofs use original pre-edit ZIP members whose SHA256 equals the historical manifest.
  Git's LF index is accepted only when the exact backed-up CRLF/LF layout (including
  mixed newlines inside quoted CSV fields) can be reconstructed byte for byte.
  No historical manifest/reference hash, CSV serialization or repository normalization
  is changed. `results/final_revision_2026-12-11/authorized_edits_manifest.json` pins
  each authorized index digest and its cell before/after values.
- The two cell-edit files each contain precisely 15 DEV `human_label` removals; the
  other five CSVs in the ten-file investigation have no cell-content changes.
  Model-suggestion corrections were already present in those historical originals;
  no `model_suggested_label` cell was changed by this audit.
- Updated ledgers: `results/measurement_revision_v1/article_revision_log.md` and
  `results/measurement_revision_v1/stage_status.csv`, each pinned to its staged hash.
  The historical sealed judge key is **excluded by design**, not a missing-input pass:
  it must be absent from the index, while its private original hash is independently
  checked. No file under `private_do_not_share_with_coders/` is staged.
- `python -m src.check_review_supplement --index-history-only --original-backup
  <LOCAL_BACKUP>`: exit 0, unresolved 0. Unit tests: 75/76 pass, 1 existing skip.
  Full historical supplement execution still requires sealed local inputs and must
  not be confused with this staged-byte inventory or a completed human annotation.
- Staged PDF: 170150 bytes, md5 `327ea5d29dbae3c23e3079b1234c3d22`; TeX unchanged.
  Private-object/HEAD/index-path filters and staged personal-path grep are empty.
  Read-only `ls-remote` still returns `ca3a7b6ced0aae68726d44a7ef00fb698d17cfe6`.
- Per the author's "no commit/push until report" instruction, no commit or push was
  made in this round. Detailed hashes, newline counts and per-cell diffs are in
  `reports/authorized_cell_audit_2026-12-12.md`; original backups remain local only.

Current build identity and check outputs are in `results/final_revision_2026-12-11/release_ff_v1/`.
The option-B cell audit remains in `results/final_revision_2026-12-11/option_b_v1/`.
The previous `live_alignment_v2/` ledger is retained unchanged as historical evidence.
Historical response files are not evidence for this PDF's identity or annotation provenance.
Before editing, 321 files were backed up in
`<ROOT>\AppData\Local\Temp\opencode\persian_rag_final_audit_20261211T160543\pre_edit_backup.zip`.

## Status: NOT ready for a strong venue

The review repair and one live cross-backend run are internally checked, but the package is
**not** ready for submission to a venue that expects human-validated labels, repeated deployment
cost measurement, or exact backend reproduction:

- [x] **Author-selected option B applied** — the same 15 DEV `human_label` cells in each
      of four CSVs were cleared by byte-range replacement: 60 cells, each file 15 -> 0.
      Comparison with the recorded backup proves all other bytes, including model suggestions,
      identifiers, attribution notes and embedded newlines, unchanged. See `annotation_changes.json`
      and the four `*.cells.diff` files in the current ledger.
- [ ] **Human validation** — all 34 review candidates await annotation; no human review
      labels or inter-annotator agreement are available. The strict/lenient sensitivity
      analysis reads no review label. Old attribution/status records are historical, not
      evidence of completed annotation; they were deliberately not silently rewritten.
- [x] **Single live H4 probe** — Ollama BGE-M3 F16 embeddings, live retrieval/features/gate/generation;
      0.398 s/query mean end-to-end latency and +2,076 MiB sampled system GPU memory are recorded in
      `results/live_e2e_2026-12-11_v1/`.
- [ ] **Complete H4 evidence** — one run is not a repeated deployment study or a
      process-attributed full-stack memory ceiling; exact archived HuggingFace FP32
      reproduction remains unavailable.
- [x] **Independent embedding recomputation** — all 8,863 chunks and 180 TEST queries were
      recomputed with the installed Ollama backend; this is a cross-backend test, not a
      byte-identical reproduction.
- [ ] **Publication of this revision** — read-only `git ls-remote --symref origin HEAD refs/heads/main`
      returned `ca3a7b6ced0aae68726d44a7ef00fb698d17cfe6`. Its existing local object lacks the
      review/live-run supplements and differs from this manuscript. No fetch or push was run.
- [ ] **Private-key publication blocker** — public main and its reachable path history contain
      no `private_do_not_share_with_coders` files, but three such files are already tracked in
      unpublished local history (v2 judge key; v3 dataset and judge keys). Excluding them from
      staging does not remove those ancestors: do not push current local history. No deletion,
       history rewrite or remote change was authorised/performed. The blocker record is local
       only and is not part of the release index.

The following rows report checks, not a submission-readiness determination.

## Verified in this working copy (2026-12-11)

- [x] **Rebuilt PDF** — `paper/paper_en_ieee.pdf`, 6 pages, 170,150 bytes,
      md5 `327ea5d29dbae3c23e3079b1234c3d22`,
      file sha256 `39a808b57444ed4e43abdd70204349213c48c899a7c6fedbe07695539605af91`,
      text sha256 `cc30b30ec3cfd7d5f06dcdd26d796f32ee993c9bc8402e57d8fa857e74a729fb`;
      0 overfull boxes, 0 missing characters, 0 undefined references; font audit reports
      7/7 embedded faces and 99.8% TeX Gyre Termes. Log retains 9 underfull hboxes,
      1 underfull vbox and a Fontconfig configuration warning in build stderr.
      Text hashes use the installed Xpdf 4.06 `pdftotext -enc UTF-8`, not Git's 4.00
      executable, which emits invalid UTF-8 for supplementary mathematical characters.
- [x] **Licences** — MIT for code (`LICENSE`), CC BY-SA 4.0 for data (`DATA_LICENSE`)
- [x] **Strict/lenient sensitivity computed from the text rule, no label read** —
      B 0.8963 -> 0.9556 UAR, C 0.1778 unchanged; reported as a sensitivity analysis, not
      as a replacement accuracy
- [x] **Review supplement produced create-only** — `results/review_revision_2026-12-10_v3/`
      (v1/v2 carry `FAILED_RUN.md`). The prior expected 28/29 result flagged two intentionally
      updated historical documents, `article_revision_log.md` and `stage_status.csv`.
      After option B, two authorised DEV CSV edits also mismatch that original inventory:
      `annotation/dev_all_systems_review.csv` and `annotation/dev_B_canonical_plus_extra.csv`
      under `results/measurement_revision_v1/`. Thus 187/191 entries remain byte-identical.
      No historical reference hash was rewritten and no check was weakened.
- [ ] **All supplemental checks pass** — 28/29, exit 1, expected historical-hash failure
      for exactly those four files; the other 28 assertions pass. Number/table checks exit 0.
- [x] **Checks are read-only** — `src/check_review_supplement.py` makes no model calls and
      writes nothing; the supplement generators refuse an existing output directory
- [x] **Citation metadata** — `CITATION.cff` carries the new title and abstract, including
      "Full-stack cost and human-validated accuracy remain unmeasured"
- [x] **Response to the review** — `reports/review_response_2026-12-10_fa.md` answers all
       12 findings and lists what remains open
- [x] **Live cross-backend E2E run** — 176/180 ordered top-five lists match, 180/180 gate
      decisions agree with the archive, 78 live generation calls; historical inputs unchanged

## Check results, all rerun on 2026-12-11

| Item | State | Evidence / command |
|---|---|---|
| Headline numbers | 97/97, exit 0; includes τ=0.10 by seed and strict/lenient changes | `python src/verify_numbers.py` |
| Printed table cells | 127/127, exit 0; includes live Table V rows and Table IV totals | `python src/check_tables.py` |
| Table I citation column | 9/9, exit 0 | `python src/check_table1.py` |
| Live alignment | 30/30, exit 0; PDF sections, summary.json, Abstract, Table I/V, memory scope | `python -m src.check_live_alignment --pdf-text results/final_revision_2026-12-11/release_ff_v1/final_pdf.txt` |
| Unit tests | 50 discovered, 49 pass, 1 skip (needs `HUMAN_DEV_LABELS`), exit 0; includes 8 new byte-preservation tests | `python -m unittest discover -s tests -v` |
| Review supplement audit | staged-blob classification: exact, verified redaction, line-ending-only, verified redaction + line-ending, and 4 unresolved expected files; full supplement remains 28/29 on the working tree | `results/final_revision_2026-12-11/release_ff_v1/`, staged-blob audit ledger |
| Annotation cells | four CSVs each 15 -> 0; 60 cells only, all other bytes identical to backup; TEST remains empty | `option_b_v1/annotation_changes.json`, four `*.cells.diff` files |
| Annotation structure | full pair 1/1 and DEV pair 1/1, exit 0; no double-labelled DEV pairs, kappa unavailable (exit 1) | `annotation_validate.stdout.txt`, `annotation_dev_validate.stdout.txt`, `annotation_kappa.stdout.txt` |
| Layout | 0 overfull, 0 missing char, 0 undefined ref, 7/7 embedded faces, Termes 99.8 % | `paper/paper_en_ieee.log`, `python src/audit_pdf_fonts.py paper/paper_en_ieee.pdf` |
| Figures | one figure (`fig:risk`), referenced twice; the legacy error figure is not in the paper | `grep -o '\\ref{fig:[^}]*}' paper/paper_en_ieee.tex` |
| Build | offline: `--only-cached`, exit 0, 6 pages; no font/margin/leading edits | `results/final_revision_2026-12-11/release_ff_v1/final_identity.json` |
| Forbidden PDF strings | 0 matches | `final_identity.json`: `Fig\. 2\|Fig\. 3\|old draft\|settles it\|misjudgment\|is not supported` |
| Raw arithmetic | CSV and prediction recomputation agree; live values read from `results/live_e2e_2026-12-11_v1/summary.json` | `python -m src.final_revision_audit all`; `python -m src.check_live_alignment` |
| Prior-round path scan/redaction (historical) | after path-only redaction, zero matches in the three requested `results/` folders and 62 unchanged protected files at that time; option B subsequently changes the two authorised measurement-annotation CSVs | `results/final_revision_2026-12-11/live_alignment_v2/path_redaction_log.json`, `untouched_inputs.json`; current exception ledger: `option_b_v1/annotation_changes.json` |
| CI workflow | `.github/workflows/checks.yml` repeats the four number checks on every push, CPython 3.14.7 pinned | `.github/workflows/checks.yml` |
| Live cross-backend run | PASS: 176/180 top-five lists, 180/180 gate decisions, 78 generation calls | `results/live_e2e_2026-12-11_v1/summary.json` |
| GPU baseline comparability | live 3379 MiB vs historical seed-1 1791 = 3128 - 1337 MiB, about 1.89x; live +2076 is not directly comparable with Table V's historical VRAM column | `results/live_e2e_2026-12-11_v1/summary.json:memory`, `results/recomputed.json:memory.baseline`, `option_b_v1/gpu_baseline_arithmetic.json` |
| Fresh public-clone inspection | `private` path filter: empty output, exit 1; historical personal-path grep: 130 matching lines, exit 0, 18 reachable commits | `option_b_v1/remote_read_only_audit.json`; verbatim outputs kept in external audit directory, excluded from staging |

## Review repair artifacts

| Artifact | State |
|---|---|
| `reports/review_response_2026-12-10_fa.md` | 12-item response with numbers and open limits |
| `results/review_revision_2026-12-10_v3/` | final supplement: IE subgroups (14/52 vs 2/38), fresh C generation (78 calls/seed, 74/76/74 byte matches), masked 50-answer queues, 3B judge (27/50, κ=0.161) |
| `src/review_supplement.py`, `src/local_validation.py` | generators; create-only outputs, installed models only |
| `src/check_review_supplement.py` | 29-check read-only audit |
| `src/recompute.py`, `src/matched_bootstrap.py` | marked LEGACY; they write historical paths and are not entry points |
| `README.md`, `CITATION.cff` | new title, review-repair section, commands without `pip` |
| `docs/paper_revision_audit.md`, `docs/revision_report.md` | banner HISTORICAL; not references for the current version |

## Deliberately not claimed

- **Human accuracy or κ**: اندازه‌گیری نشد. Unverified DEV cells were cleared under option B;
  no semantic annotation or agreement was measured; strict/lenient results read no review label.
- **Second-judge replacement**: the local Qwen2.5-3B run (κ=0.161) is a sensitivity check
  with an archived digest and prompt, not ground truth and not a new Table I.
- **Historical Table I C cost**: remains replay-based; the live run is a separate single
  cross-backend measurement and does not replace historical table values.
- **General H4/full-stack memory**: live C latency is 0.398 s/query in one Ollama F16
  run; historical C's 0.44 s is composite. One sampled GPU run is not a process-attributed
  ceiling, repeated deployment estimate, or exact HuggingFace-backend result.
- **Multi-feature gate superiority**: relevance alone carries most of the effect; the
  paper claims an inspectable trade-off, not an architectural contribution.
- **Development seeds 2 and 3**: absent from the archive, not invented.
- **Byte-exact corpus reproduction**: records carry no `oldid` or download date.

## Previous option-B round (historical; superseded for current release preflight)

No push, working-repository fetch or remote mutation was run. A separate fresh clone
was created for read-only history inspection. Remote `main` read as
`ca3a7b6ced0aae68726d44a7ef00fb698d17cfe6`; local HEAD is `5686868` (four commits ahead).
This audit remains uncommitted. Publication wording is "will be released ... upon acceptance".
No push command is part of the current staging/commit proposal. Git index, HEAD and working
remote configuration are checked against the pre-edit hashes; no model was run or downloaded.

## Applied author decision and publication wording

The author selected B. Limitations (vi) now says: “The 34 review candidates await annotation;
no human review labels or inter-annotator agreement are available. The strict/lenient
sensitivity analysis reads no review label.” README records the unverified values introduced
in `ca3a7b6`, the 60-cell clearing in this uncommitted revision, and their non-use in paper numbers.
Only TeX source text was edited; the PDF was then generated from it. On the author's new
release instruction, the Conclusion's final sentence now reads “The revised manuscript and
supplements are released at https://github.com/MRAVLM/evidence-aware-persian-rag.” The previous
“will be released ... upon acceptance” version is retained in the option-B historical ledger.
This is the prepared release wording, not evidence that publication has occurred; a normal
fast-forward push is authorised only after every required stop gate is green.

The masked DEV sheet shares all 15 source keys with `labeling_sheet_*`. Clearing removes
prefilled-label leakage, but stable text/IDs and unchanged attribution notes still permit
linkage; it does not establish blinding. No private mapping was copied into the release.
`annotation/status.json`, `annotation/README.md`, `strict_lenient_provenance.json` and
`stage_status.csv` retain historical claims; current state is in the option-B ledger.
The historical supplement hashes are CRLF byte hashes, while Git's Windows index may
contain LF-normalized blobs; the staged audit reports line-ending-only classes explicitly
and does not rewrite the historical manifests. The local blocker record is not in the repository.
`HUMAN_DEV_LABELS` remains unset and its test unchanged/skipped. The supplement checker still
needs local sealed review keys; its complete public-clone execution was not measured.
