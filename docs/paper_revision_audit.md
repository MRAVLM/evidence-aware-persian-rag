# Final audit and repair — Evidence-Aware Abstention in Local Persian RAG

> **HISTORICAL REPORT (5 December 2026) — not a description of the current tree.**
> Its paths (`final_revision/`) no longer exist, `revised/` is now a Git repository,
> and the paper has since been retitled *Transparent Retrieval Thresholds for
> Abstention in Local Persian RAG*. For the current state use `README.md`,
> `SUBMISSION_CHECKLIST.md` and `reports/review_response_2026-12-10_fa.md`.

Deliverable at the time: `final_revision/paper_en_ieee.pdf` — 6 pages, IEEE conference, body font Times (TeX Gyre Termes).
Date of audit: 5 December 2026. Engine: Tectonic 0.17.0 (XeTeX).

---

## 1. Executive summary

Three real defects were found and repaired, and one previously open item was closed by
verification against publisher records.

1. **Typography was wrong and is now fixed.** The paper was set in Latin Modern, not Times.
   The cause was not a missing package: `mathptmx` declares Type1 `ptm`, and Tectonic runs
   XeTeX, whose default encoding is TU, which has no shapes for Type1 Times. The log said so
   literally — ``Font shape `TU/ptm/m/n' undefined`` — and LaTeX silently fell back to Latin
   Modern for every text font. The fix is `fontspec` + `unicode-math` with TeX Gyre Termes
   (the URW Times clone) and TeX Gyre Termes Math, all OpenType, which XeTeX can embed. The
   rebuilt PDF is **99.8 % TeX Gyre Termes characters and 0 characters of Latin Modern**.
2. **The figures were unreadable at their printed size.** Drawn at 3.4 in with 8 pt type and
   printed at 1.255 in, every label came out at **2.95 pt**. Figures 1–2 are now drawn at their
   final printed width (2.505 in) and printed at 2.615 in, so their type lands at
   **8.35 pt** (ticks 6.79 pt). Figure 3 was a 0.53 in-tall cost chart whose axis labels were
   ~4 pt; it is replaced by **Table IV**, a four-row table carrying the same information
   (latency, VRAM, gate arithmetic, what actually executes).
3. **Reference [15] is no longer unverified.** It is arXiv:2411.02832 (PersianRAG, Hosseini
   et al., 2024), matching the bib entry exactly, and the entry honestly calls it a preprint.
   [14] (LREC 2026, pp. 7320–7330, DOI 10.63317/2ev2hvzqjmwh) and [21] (CMC 89(1):69,
   DOI 10.32604/cmc.2026.086343) were checked against the publishers' own records and match.

Everything else held: **34/34 numeric checks pass**, the bootstrap interval is confirmed and
does include zero, no citation is undefined, there are no overfull boxes, and every scientific
limitation and negative finding is still on the page.

---

## 2. Git commit audited

**No Git repository exists in this folder.** `git rev-parse HEAD` returns
`fatal: not a git repository (or any of the parent directories): .git`, at the project root and
upwards. There is therefore no commit hash, no branch and no clean/dirty status to report, and
`git push` is not possible from here (see §13). Prior reports that referred to a commit were
describing a different checkout.

Integrity of the artefacts was therefore tracked by content hash instead:

| file | MD5 | state |
|---|---|---|
| `../paper/draft.pdf` (original) | `bfaa286179ad41b61c43c7ecc8fd11b4` | **unchanged** |
| `revised/paper_en.pdf` (earlier 7-page build) | `e10242c0c0866ce547a7f8323f310750` | unchanged this round |
| `final_revision/paper_en_ieee.pdf` (deliverable) | `1420a526a7eae60d5d2e44289ddbfeda` | rebuilt from scratch in that folder |

---

## 3. Files inspected and files modified

Inspected: `paper_en_ieee.tex`, `paper_en.tex`, `paper_bilingual.tex`, `refs.bib`,
`figures/fig_{risk,errors,cost}.png`, `scripts/{recompute,matched_bootstrap,figures}.py`,
`results/{recomputed,gate_ablation}.json`, `results/ablation/{matched_coverage.csv,
matched_bootstrap.json}`, `results/predictions/*.jsonl` (+`.meta.json`, 3 seeds × 3 systems),
`data/splits/dev.jsonl`, `data/processed/corpus.jsonl`, `../reports/error_analysis.json`,
`../config.yaml`, `../requirements.txt`, `../src/*.py`, `paper_en_ieee.log`.

Modified:

| file | change |
|---|---|
| `paper_en_ieee.tex` | font stack (fontspec + Termes + Termes Math); `\abs` no longer `\mbox`; Figure 1–2 widths 0.36 → 0.75 `\columnwidth`; Figure 3 → Table IV; `\includegraphics{fig_cost}` removed |
| `scripts/figures.py` | figures drawn at print size, 400 dpi; Fig. 2 tick labels rotated 32°; typographic sizes tightened |
| `scripts/verify_numbers.py` | **new** — re-derives every headline number (34 checks) |
| `scripts/audit_pdf_fonts.py` | **new** — pdfminer per-page font/size/character audit |
| `figures/fig_risk.png`, `fig_errors.png` | regenerated at print size |

`paper_en.pdf`, `paper_bilingual.pdf`, `paper_fa.pdf` and every file under `paper/` were left
untouched. No experimental value, table cell or claim was altered in this round.

---

## 4. All corrections performed

**Typography.** `\usepackage{mathptmx}` replaced with:

```
\usepackage{fontspec}
\usepackage{unicode-math}
\setmainfont{texgyretermes}[Extension=.otf, ...]
\setmathfont{texgyretermes-math.otf}
```

`amsymb` was dropped because `unicode-math` supersedes it (loading both errors out). No font
size, margin, `\baselineskip` or column width was touched — the class still controls all of
them, so this is a typeface change and not a layout change.

**Overfull boxes.** Three `\hbox` overflows (6.3, 6.3, 23.8 pt) came from the `\mbox`-wrapped
abstention sentence and the new cost table's column labels. Removing `\mbox` (unnecessary now
that the build has no bidi) and shortening three table labels took the count to **0 overfull**
(4 underfull remain, all cosmetic).

**Figures.** Effective type size is `original × printed / original width`:

| figure | drawn | printed | body type | tick type |
|---|---|---|---|---|
| before, Fig. 1–2 | 3.4 in / 3.6 in | 1.255 in | 2.95 pt | 2.2–2.6 pt |
| after, Fig. 1 | 2.505 in | 2.615 in | **8.35 pt** | 6.79 pt |
| after, Fig. 2 | 2.505 in | 2.615 in | **8.35 pt** | 6.79 pt |
| before, Fig. 3 | 5.8 in | 1.285 in | 1.8 pt | — |
| after, Table IV | — | full column | 8 pt (`\footnotesize`) | — |

Table IV keeps every number the figure encoded (0.95±0.10 / 0.91±0.02 / 0.44±0.04 s;
1477±137 / 1317±130 MiB; gate 0.002 s per 180 questions) and adds the interpretation the
caption used to carry in prose: C is a filter over A, so its memory row is A's footprint, not a
C-only measurement.

---

## 5. Final per-page font report

Independently measured with `pdfminer.six` (`scripts/audit_pdf_fonts.py`); full output in
`final_revision/FONT_REPORT.txt`.

| page | body 10 pt | title 23.9 pt | tables 8–9 pt | math | italic / bold |
|---|---|---|---|---|---|
| 1 | 2 592 Termes-Regular | Termes-Regular | — | 0 | 1 504 Termes-Bold |
| 4 | 4 429 Termes-Regular | — | 8.0, 9.0 pt | 97 | 66 italic, 24 bold |
| 5 | 3 482 Termes-Regular | — | 8.0 pt | 34 | 233 italic, 16 bold |
| 6 | 3 636 Termes-Regular | — | 8.0 pt | 5 | 1 388 italic |

Document totals: **27 085 characters**, of which 27 044 (**99.8 %**) are TeX Gyre Termes
(Regular 22 809, Italic 2 178, Bold 1 670, BoldItalic 18) and 369 are TeX Gyre Termes Math.
The only other face is TeX Gyre Cursor, 41 characters, used by the single `\texttt`
identifier. **Latin Modern and Computer Modern appear zero times.** All fonts are embedded
and subsetted; `pdffonts` is not installed on this machine, so the pypdf resource walk and
pdfminer both report them.

Roles: title 23.9 pt Termes-Regular; author 11 pt; section headings 10 pt SmallCaps/Bold;
body 10 pt; table bodies 8 pt; captions 8 pt; footnote block 8 pt.

---

## 6. Figure-size and readability report

Figure 1 (risk–coverage): plotted values unchanged, 8.35 pt labels, legend 6.79 pt, error bars
retained. Figure 2 (error taxonomy): 8.35 pt axis type, six rotated category labels at 6.79 pt,
no collisions at print size. Both are single-column floats and fit without widowing.

Both figures were inspected as rendered page images, not only as LaTeX output: page 1
(title/abstract/two-column start), page 4 (Tables I–III), page 5 (both figures plus Table IV),
page 6 (references) all show correct two-column alignment, no clipping, no column overflow,
consistent type, correct caption spacing and no float stranded from its text.

---

## 7. Numerical consistency results

`scripts/verify_numbers.py` recomputes each value from `results/` and `reports/` only:

```
34/34 checks pass; 0 fail
A UAR 0.996 → 0.9963      B 0.896 → 0.8963      C 0.178 → 0.1778
A cov 1.000 → 1.0000      B 0.959 → 0.9593      C 0.689 → 0.6889
latency 0.95 / 0.91 / 0.44 s → 0.9513 / 0.9118 / 0.4394 (sd 0.0972 / 0.0243 / 0.0411)
VRAM +1477±137 (A), +1317±130 (B) → 1477.33, 1317.33; run range 1337–1610
A absolute peak 3128 MiB; B 2696 MiB; A process RSS 247.3 MiB
C wrong abstentions 84 over 3 seeds = 28/90 = 31.1 %
```

The four memory notions are kept apart everywhere in the text and in Table IV: *peak VRAM*
(A 3128 MiB, B 2696 MiB), *additional generator VRAM above the idle desktop baseline*
(1477 / 1317 MiB), *gate-only memory* (0 MiB — it loads no model), and *process RSS*
(247 MiB). The paper never claims a measured total for a deployed C; Table IV states instead
that C's cell is A's footprint because C calls A's generator. C is described throughout as a
deterministic gate over replayed scores that reuses A's accepted answers, never as a third
generator.

---

## 8. Tables II, III and the bootstrap

Table II (variant ablation) and Table III (matched coverage) were re-derived from
`results/gate_ablation.json` and `results/ablation/matched_coverage.csv`; all nine printed
cells match, including 0.600 → 0.156/0.122, 0.689 → 0.211/0.178, 0.700 → 0.222/0.178 and
0.800 → 0.278/0.311. The negative finding is preserved and stated explicitly: at 0.600 and
0.700 relevance alone is *better* than the full gate, and the ordering only reverses at 0.800.
The conflict term's weight is zero and the text says the cue "carries no signal".

Bootstrap, re-run from source (`scripts/matched_bootstrap.py`, 10 000 resamples, resampling
unit = the 180 test items, paired):

- comparison is **UAR(relevance) − UAR(gate)** at coverage 0.700: 0.2222 − 0.1778 = **+0.0444**
  = 4 items of 90;
- 95 % interval **[−0.0460, +0.1375]**, **includes zero**, so no statistically distinguishable
  advantage is claimed;
- the printed `[−0.05, +0.14]` is the correct two-decimal rounding of that interval;
- at 0.689 the same computation gives +0.0333 (3 items), [−0.0541, +0.1236].

---

## 9. Reference verification results

22 citation keys are used and 22 are defined; **0 undefined citations, 0 undefined references**.
`refs.bib` also holds 8 entries that are never cited (`es2024ragas`, `gao2023rarr`,
`geifman2017selective`, `jin2024quantization`, `laban2022summac`, `mallen2023trust`,
`mundler2024selfcontradictory`, `saadfalcon2024ares`); BibTeX does not print unused entries,
so they do not affect the PDF, but they are dead weight.

Verified against publisher or index records in this round:

| ref | metadata checked | result |
|---|---|---|
| [14] Hosseinbeigi et al. | LREC 2026, pp. 7320–7330, DOI 10.63317/2ev2hvzqjmwh, ACL Anthology 2026.lrec-1.580 | **matches** (ACL lists Shalchian/Seif Kashani/Asghari in a different order than the bib) |
| [15] Hosseini et al. | arXiv:2411.02832, 2024, "PersianRAG: A Retrieval-Augmented Generation System for Persian Language" | **matches**; a preprint, and the bib entry says so |
| [21] Zhang and Wu | CMC 89(1):69, 2026, DOI 10.32604/cmc.2026.086343, five-level evidence benchmark | **matches** |

Not independently verified in this round: the page ranges and volumes of the older,
well-known references ([1]–[13], [16]–[20], [22]); their titles, authors and venues are
consistent with the bibliography and with common knowledge of those works, but they were not
re-checked against publisher pages one by one, and the report does not claim they were.

---

## 10. Reproducibility assessment

**PARTIAL.** Recomputable from what is stored here:

- raw predictions for all three seeds and all three systems — `results/predictions/*.jsonl`
  with matching `.meta.json` (model, quantisation, runtime, seed, prompt);
- fixed split — `data/splits/dev.jsonl`; corpus — `data/processed/corpus.jsonl` (304 articles);
- every table and figure — `scripts/recompute.py`, `scripts/matched_bootstrap.py`,
  `scripts/figures.py`, re-run here, exit 0;
- gate weights, frozen τ* = 0.75, rescaling bounds and the whole τ grid — `results/gate_ablation.json`;
- prompts and retrieval configuration — `src/prompts.py`, `src/retrieval.py`, `config.yaml`;
- environment — `requirements.txt`; hardware and runtime — RTX 4060, 8188 MiB, recorded in
  `results/recomputed.json` and the measurement log.

**Not reproducible here, and the paper says so:** the BGE-M3 checkpoint (2.3 GB) is not in the
repository, so C's scores are *replayed* rather than recomputed from fresh embeddings — the
replay reproduces all 180 archived values and re-deriving coverage from chunk texts agrees to
1.5×10⁻⁴, but the gate was not re-fitted on newly embedded data. A full end-to-end rerun also
needs the quantised generator weights, which are likewise not distributed. The summary JSON
files alone would not be enough; the raw per-item predictions and the scripts are what make the
numbers checkable, and both are present.

---

## 11. Scientific limitations preserved

All twelve are on the page, in §V-F and the closing sentences, with nothing softened:

single annotator; no inter-annotator agreement; one Persian Wikipedia corpus; retrieval
saturation (Recall@5 = 1.00 on 304 articles); binary answerable/IE labels; the gate and the
dataset sharing a lexical notion of evidence (construction artifacts); a weak, unstable judge
(87 %, κ = 0.73 on 30 items; 70 %, κ = 0.13 on another 30, so accuracy is an upper bound);
quantisation, runtime and seed confounded in the archived run (0.896 here vs 0.611 there);
C's scores replayed rather than recomputed; C not generating answers of its own; conflicting
evidence out of scope; no established transfer to another domain or language.

Negative findings retained verbatim in the built PDF: "H4 is not supported"; the gate's
abstention power coming mostly from retrieval relevance; relevance alone beating the gate at
0.600/0.700; the 28-of-90 refusal cost; the zero-weight conflict cue (AUC 0.55 dev / 0.53 test);
"Diagnostic only, not a deployed operating point" on Table III.

---

## 12. Final PDF and compilation status

- `final_revision/paper_en_ieee.pdf` — **6 pages**, IEEEtran conference, all fonts embedded,
  99.8 % Times.
- Compilation: `./.tmpbuild/msvc/tectonic.exe --keep-logs paper_en_ieee.tex`,
  **exit 0**, 0 errors, **0 overfull hboxes**, 4 underfull hboxes (loose lines, no visual
  defect), 0 undefined citations, 0 undefined references, 0 missing figures.
- Within the 6-page limit; no font size, margin or line-spacing hack was used to reach it.

---

## 13. Remaining unresolved issues

1. **No Git repository and no remote**, so nothing was pushed. This folder is not under version
   control (`fatal: not a git repository`). Pushing also requires a decision the audit cannot
   make on its own: the repository would contain raw predictions, corpus and configuration, so
   the target must be a **private** repository. See §15 for the exact commands.
2. **Unused bibliography entries** (8) — harmless to the PDF, but they should be pruned or
   cited before release.
3. **Author-order mismatch in [14]** between the bib entry and the ACL Anthology record; the
   ACL ordering (Hosseinbeigi, Shalchian, Seif Kashani, Asghari, Abbasi) is authoritative.
4. **Reference metadata for [1]–[13], [16]–[20], [22]** was not re-checked against publisher
   pages in this round.
5. **Page 6 ends mid-column** — the bibliography finishes before the column does; this is
   normal for a 6-page IEEE submission but means the paper is slightly short of a full six
   pages.
6. **Persian-language versions** (`paper_fa.pdf`, `paper_bilingual.pdf`) were not rebuilt and
   still carry the old wording and the Latin Modern build; they are not submission artefacts.
7. **`mathptmx`'s Type1 route is still the documented trap** — anyone rebuilding this source on
   a pdfLaTeX machine can keep `mathptmx`; on Tectonic/XeTeX the fontspec stack in
   `final_revision/paper_en_ieee.tex` is the correct one. A comment in the source says so.

---

## 14. Verdict per audit category

| category | verdict | evidence |
|---|---|---|
| Repository/source inspection | **PARTIAL** | all sources and artefacts located and read; no Git repository exists to inspect |
| Font repair and embedding | **PASS** | 99.8 % Termes, 0 Latin Modern, all embedded (pdfminer + pypdf) |
| Figure/layout repair | **PASS** | 8.35 pt effective type (was 2.95 pt); Fig. 3 → Table IV; 0 overfull; pages inspected visually |
| Numerical audit | **PASS** | 34/34 checks recomputed from results |
| Ablation/bootstrap | **PASS** | interval reproduced, includes zero, 4 items of 90, comparison defined as UAR(rel) − UAR(gate) |
| Limitations preserved | **PASS** | all twelve present; negative findings intact |
| References | **PARTIAL** | 0 undefined; [14], [15], [21] verified; older entries and 8 unused keys not fully checked |
| Reproducibility | **PARTIAL** | predictions, splits, scripts, prompts, gate config present; BGE-M3 and generator weights absent, C replayed |
| Build/validation | **PASS** | exit 0, 6 pages, 0 overfull, 0 undefined refs, originals unchanged by hash |
| GitHub publication | **FAIL / not attempted** | no repository, no remote, and publishing private research data was out of scope for this audit |

---

## 15. Deliverables

```
revised/final_revision/
├── paper_en_ieee.pdf        ← the submission artefact (6 pages, Times)
├── paper_en_ieee.tex        ← the exact source that built it
├── refs.bib                 ← bibliography (22 used entries)
├── figures/fig_risk.png     ← regenerated at print size, 400 dpi
├── figures/fig_errors.png
├── FONT_REPORT.txt          ← raw per-page pdfminer output
├── FINAL_AUDIT_REPORT.md    ← this report
└── scripts/                 ← recompute.py, matched_bootstrap.py, figures.py,
                               verify_numbers.py, audit_pdf_fonts.py
```

Rebuild (from `revised/`):

```
./.tmpbuild/msvc/tectonic.exe --keep-logs final_revision/paper_en_ieee.tex
```

Re-verify:

```
python scripts/verify_numbers.py        # 34/34
python scripts/audit_pdf_fonts.py final_revision/paper_en_ieee.pdf
```

To publish (only with an explicit decision to host private data):

```
cd revised/final_revision
git init && git add . && git commit -m "Final audit revision: Times font, readable figures, cost table"
git remote add origin git@github.com:<owner>/<private-repo>.git
git push -u origin main
```
