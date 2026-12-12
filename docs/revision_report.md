# Revision Report (verified against the built PDFs)

> **HISTORICAL REPORT (5 December 2026).** Describes the build state of that date
> only; paths and file layout have changed since (the paper now lives at
> `paper/paper_en_ieee.tex`). Current status: `README.md` and
> `SUBMISSION_CHECKLIST.md`.

**Status: the earlier version of this file was wrong.** It reported edits and a compilation that had not happened. This version records only what is on disk now, and every claim below is tied to a command whose output is reproduced in `BUILD_EVIDENCE.txt`.

Date of this build: 2026-12-05.

## 0. What was actually broken

| Claim in the previous report | Reality found on 2026-12-05 |
|---|---|
| "paper_en_ieee.pdf compiled, 6 pages" | No `paper_en_ieee.pdf` existed at all. |
| `paper_en_ieee.tex` was the IEEE version | It was a 7.9 KB stub that ended mid-sentence (`...the two combined give the coverage compon`), had two `\maketitle`, and no `\bibliography`. |
| Numbers "recomputed" | `revised/scripts/recompute.py` aborted with `ModuleNotFoundError: No module named 'src'`; my own `ROOT = parents[1]` change had broken it. |
| PDFs reflect the edits | `paper_en.pdf` and `paper_bilingual.pdf` were dated 15:53 and 16:15, older than the 17:34 source; `pdftotext` still contained "desktop baseline of about 1.8", "which gives the run mean exactly" and "recovers most of the effect". |
| No TeX engine available | True and unreported: `tectonic`, `pdflatex`, `xelatex`, `latexmk` were all absent, so nothing could have been built. |

## 1. Toolchain used now

No TeX distribution was installed. A portable **Tectonic 0.17.0** (msvc build) was downloaded into `revised/.tmpbuild/msvc/tectonic.exe` and used for every PDF below. The GNU build was tried first and failed (`api-ms-win-core-winrt-error-l1-1-0.dll` missing). `pdfinfo` and `pdffonts` are **not installed on this machine**; page counts below come from the engine's own log line plus `pdftotext` formfeeds, and font information comes from the `.log`, not from `pdffonts`.

## 2. Rebuilt artefacts (page counts from two independent sources)

| File | `.log` says | `pdftotext` pages | Notes |
|---|---|---|---|
| `paper_en_ieee.pdf` | 6 pages | 6 | IEEEtran, no fontspec/polyglossia/manual Times |
| `paper_en.pdf` | 7 pages | 7 | IEEEtran **with** fontspec (B Nazanin unresolved here, see §7) |
| `paper_bilingual.pdf` | 18 pages | 18 | English + Persian |
| `paper_fa.pdf` | 11 pages | 11 | Persian |

## 3. The six mandatory reforms, with grep evidence

All checks below were run on `pdftotext -layout` output with whitespace normalised (two-column PDFs interleave columns, so long phrases must be matched on short fragments).

### 3.1 Reference [14] (Related Work)
- Removed: `its unanswerable items are not scored as a decision with a coverage cost` → **0 occurrences**.
- Present: `A recent Persian RAG study develops Persian language models and benchmarks and studies RAG optimisation choices [14].`
- Also fixed a corruption in `paper_bilingual.tex` where the same edit had left `optimisation choices [14]. et al.\ describe` (the author name had been lost); it now reads `[14]. Hosseini et al.\ describe`.

### 3.2 Memory (V–E, abstract, conclusion)
- Removed: `desktop baseline of about 1.8`, `peak near 3.4` → **0 occurrences**.
- V–E now reads: "The generator adds 1477±137 MiB (A) and 1317±130 MiB (B) above the desktop baseline measured with the model unloaded, the add-on varying between 1337 and 1610 MiB across the three runs; the absolute peak of A is 3128 MiB on the card's 8188 MiB. The gate loads no model and its own measured peak above the baseline is 0 MiB."
- Abstract unit: `1.3--1.4 GB` → `1.29--1.44 GiB` (1317 MiB = 1.286 GiB, 1477 MiB = 1.443 GiB).
- Conclusion: `at a measured 1.4 GB` → `at a measured 1.44 GiB (1477 MiB)`.

Source of every number (`results/recomputed.json`):

| Quantity | Value | Key |
|---|---|---|
| A peak VRAM delta per seed | 1337, 1610, 1485 MiB | `vram_per_seed.baseline` |
| A mean ± SD (sample) | 1477 ± 137 MiB | computed from the three values |
| B peak VRAM delta per seed | 1267, 1465, 1220 MiB | `vram_per_seed.prompted` |
| B mean ± SD | 1317 ± 130 MiB | computed |
| A absolute peak | 3128 MiB | `memory.baseline.peak_vram_mb` |
| B absolute peak | 2696 MiB | `memory.prompted.peak_vram_mb` |
| Card total | 8188 MiB (RTX 4060) | `task4_memory.txt` |
| C (gate) own peak | 0 MiB | `vram_per_seed.evidence_aware` |

### 3.3 Latency wording
- Removed: `which gives the run mean exactly` → **0 occurrences**.
- Now: `which reproduces the run mean (0.44 s)`.

### 3.4 Ablation at matched coverage — actually computed now
`scripts/recompute.py` was repaired (see §4) and extended with a matched-coverage sweep that writes `results/ablation/matched_coverage.csv`. For each variant and each target coverage, the threshold is moved so the same number of answerable items is accepted, and the achieved coverage is printed because 90 items move in steps of 1/90. These thresholds are **diagnostic only** — the deployed operating point stays frozen at τ\*=0.75 on development, so R4 is respected.

| Score | cov 0.600 | cov 0.644 | cov 0.689 | cov 0.700 | cov 0.800 |
|---|---|---|---|---|---|
| relevance *r* only | 0.156 | 0.167 | 0.211 | **0.222** | **0.278** |
| coverage (*r*,*t*) | 0.122 | 0.156 | 0.189 | 0.189 | 0.278 |
| full gate (frozen *w*) | 0.122 | 0.144 | 0.178 | **0.178** | 0.311 |

**Consequence for the claim.** At matched coverage the gate is better than relevance alone by 0.022–0.044 UAR between coverage 0.60 and 0.70, and *worse* at 0.80. Relevance alone recovers about 94 % of the gate's reduction over the prompt (0.896→0.222 vs 0.896→0.178) but not all of it. The text was therefore changed from the unqualified "a single relevance score recovers most of the effect" to the quantified form:
- Abstract: "At matched coverage 0.700 a single relevance score reaches 0.222 against the gate's 0.178, so retrieval relevance alone carries most of the abstention signal; the conflict cue adds nothing."
- Conclusion: "at matched coverage 0.700 a single cosine score reaches 0.222 against the gate's 0.178".
- A new **Table III** (`tab:matched`) carries the sweep.

### 3.5 τ-grid transparency
Table II's caption now ends: "Variants search τ over all achievable operating points on development; the deployed gate uses τ on the 0.05 grid of Section III-C." (verified present: `Variants search` = 1 in the PDF).

### 3.6 AUC wording
"The old draft's 0.45 is exactly 1 − 0.55, an artefact of reading the score with the positive class reversed, not a second measurement." The paper states positive class = answerable and reports 0.55 (development) / 0.53 (test).

## 4. Defect I introduced and then fixed

`scripts/recompute.py` had `ROOT = parents[1]` after my earlier edit, which removed `revised/` from the path where `src/` lives and broke the import. It now uses two roots:

```python
PROJ = Path(__file__).resolve().parents[2]   # src/, data/
OUT  = Path(__file__).resolve().parents[1]   # revised/
RES  = OUT/"results" if (OUT/"results"/"predictions").is_dir() else PROJ/"results"
DATA = PROJ/"data"
```

`python scripts/recompute.py` now exits 0 and regenerates `results/recomputed.json`, `results/gate_ablation.json` and `results/ablation/matched_coverage.csv` from `results/predictions/*.jsonl`.

## 5. Six-page constraint (R6)

`paper_en_ieee.tex` is generated from `paper_en.tex` by `make_ieee.py`: fontspec, polyglossia, `\setmainfont`, `\setsansfont`, `\newfontfamily` and the Persian `\abs` macro are removed, and `\abs` becomes an English sentence. **No font size, margin or line-spacing value was changed.** The document uses IEEEtran's default Computer Modern.

Reaching six pages required prose compression only (ten paragraphs tightened across four passes, every number preserved). Figure widths were reduced (0.78→0.44, 0.62→0.44, 0.42→0.26 of the column/text width) and `\tabcolsep` in Table I from 4 pt to 2.5 pt. IEEEtran's float fractions were relaxed (`\topfraction`, `\bottomfraction`, `\textfraction`, `\floatpagefraction`). All of these are layout decisions, not font or margin changes.

`paper_en.pdf` (the fontspec variant) remains **7 pages**; it is an intermediate artefact, not the submission build.

## 6. Not done / limitations of this revision

1. **`pdfinfo` and `pdffonts` were not run** — neither is installed. Font statements come from the `.log`; page counts from the engine log and `pdftotext`.
2. **`paper_fa.pdf` content was not updated.** `paper_fa.tex` is the Persian translation and I did not re-translate the revised passages into it; it was only rebuilt. Its English-string grep is clean because the strings are Persian.
3. **`paper_bilingual.pdf` has no Table III.** It received all the text fixes but not the new matched-coverage table; the tables are shared from the English source, which was not regenerated into the bilingual build.
4. **B Nazanin is unresolved on this machine** (`Fontconfig error: Cannot load default config file`). `paper_en.pdf` and `paper_bilingual.pdf` therefore lost the Persian glyph run; the Persian abstention sentence in `paper_en.pdf` may render with a fallback. This is the same class of problem as the TUF counts already documented, but here it is a *missing font*, not a glyph gap. It needs a machine with B Nazanin installed to confirm.
5. **Reference [15] was not verified** against an IKT/JLT proceedings page; it remains as in `refs.bib` and should be treated as unverified.
6. Prose was compressed to reach six pages. A reviewer should diff `paper_en.tex` against `paper_en_ieee.tex` to confirm no claim was dropped rather than shortened.

## 7. Reproduce

```
cd revised
./.tmpbuild/msvc/tectonic.exe --keep-logs paper_en_ieee.tex   # 6 pages
python scripts/recompute.py                                   # numbers + matched_coverage.csv
pdftotext -layout paper_en_ieee.pdf - | grep -c "desktop baseline of about 1.8"   # 0
```

---

## Round 3 — Times font, and honest wording for the ablation gap

Engine: Tectonic 0.17.0 (XeTeX), command
`./.tmpbuild/msvc/tectonic.exe --keep-logs paper_en_ieee.tex`.

### 3.1 Font
The previous build was Computer Modern (`CMR9/10`, `CMMI*`, `CMSY*`, `CMEX10`),
which is not the IEEE body font. `\usepackage{mathptmx}` was inserted directly
after `\usepackage{url}` in `paper_en_ieee.tex`. Measured with the pypdf script:
the upright body font is now `/NimbusRomNo9L-Regu` (the URW Times clone that
mathptmx ships) with `/NimbusRomNo9L-ReguItal` for italics; `CMR10`, `CMMI10`,
`CMSY10`, `CMEX10` and `StandardSymL` remain for mathematics only. All fonts are
embedded. No font size, margin, line spacing or column width was changed —
mathptmx swaps the typeface and nothing else.

### 3.2 The ablation gap is not significant
`scripts/matched_bootstrap.py` (paired over the 180 test items, rank-based,
10,000 resamples) writes `results/ablation/matched_bootstrap.json`:

| coverage | k | UAR relevance | UAR gate | diff | IE items | 95 % CI | excludes 0 |
|---|---|---|---|---|---|---|---|
| 0.689 | 62 | 0.2111 (19/90) | 0.1778 (16/90) | +0.0333 | 3 | [-0.0541, +0.1236] | no |
| 0.700 | 63 | 0.2222 (20/90) | 0.1778 (16/90) | +0.0444 | 4 | [-0.0460, +0.1375] | no |

Consequences applied to the text:

1. "The gate wins by 0.022-0.044" is gone. Section V now says the gap is "two to
   four IE items out of 90 between coverages 0.64 and 0.70", reports the interval
   `[-0.05, +0.14]`, and states "these data do not separate the two scores". The
   abstract writes "four items of 90" and the conclusion writes "four items of 90,
   and the conflict cue carries no signal".
2. The "94 % of the gate's reduction" ratio was removed. It compared the test UAR
   at coverage 0.700 against variant B's UAR at coverage 0.959, i.e. two different
   coverages. Its place is taken by the same-coverage statement in Table III.
3. The sentence "the multi-feature design buys 2.2 points of coverage" was found
   in the source and rewritten to agree with Table III: "compared at equal
   coverage the multi-feature score answers two to four fewer IE items per 90 than
   relevance alone up to coverage 0.70 (Table III): a small gain, not the source of
   the abstention effect."

### 3.3 Compression, and what it did not touch
Switching to Times did not by itself shorten the paper: with the full prose the
IEEE build was 7 pages. `compress2.py` .. `compress6.py` are therefore still
applied, together with `tabcolsep` 2.5 pt and figure widths of 0.36/0.36
columnwidth and 0.18 textwidth. The compression changed prose only. Counted in
`pdftotext` of the built PDF, these still appear once each: "Five limitations",
"H4 is not supported", "does not work"; twice each: "upper bound", "confounded",
"untested"; and the Table III note "Diagnostic only, not a deployed operating
point" survives verbatim. The full text of the built PDF is saved as
`pdftotext_paper_en_ieee.txt` (40,678 characters) so the compression can be
diffed line by line rather than trusted.

### 3.4 Final state
`paper_en_ieee.pdf`: 6 pages, body font Times (NimbusRomNo9L), every font
embedded, Table III printed as a six-column table (Score / 0.600 / 0.644 / 0.689 /
0.700 / 0.800) with the rows `relevance r only` and `coverage (r,t)`.

Still open: reference [15] is unverified; the Persian sentence is absent from the
IEEE build entirely (`\abs` was replaced by the English clause, 0 Persian macros
remain); `paper_en.pdf`, `paper_bilingual.pdf` and `paper_fa.pdf` are not
submission artefacts.
