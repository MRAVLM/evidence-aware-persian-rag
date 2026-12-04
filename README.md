# Evidence-Aware Abstention in Local Persian RAG

This repository contains the complete research package for the IEEE conference paper:
**"Evidence-Aware Abstention in Local Persian Retrieval-Augmented Generation: A Controlled Evaluation of Answerable and Insufficient-Evidence Queries"**

## Abstract

Local Persian RAG systems using small models tend to generate unsupported answers when the retrieved evidence is insufficient. This work presents a controlled evaluation of three system configurations on 300 Persian questions (150 answerable, 150 insufficient-evidence) over three seeded runs:

- **System A**: Baseline RAG that always answers (unsupported-answer rate: 0.996)
- **System B**: Prompted RAG with an evidence-aware prompt that forces the generator to produce the refusal sentence "شواهد موجود برای پاسخ قطعی کافی نیست." (rate: 0.896)
- **System C**: Evidence-aware gate that scores retrieved evidence by coverage, consistency, and conflict before generation (rate: 0.178 at coverage 0.689)

The gate reduces unsupported answers from 0.996 to 0.178 without generating on blocked questions and without adding VRAM. The prompt-only system (B) reaches 0.896 but is unstable across runtimes and quantisations. The gate's rate is identical across runtimes, making it a stable control. The price of reliability is paid in coverage: 28 of 90 answerable questions are refused (31.1%).

## Research Questions

1. **H1**: The baseline produces many unsupported answers on insufficient-evidence queries.
2. **H2**: The evidence-aware prompt reduces unsupported answers but raises wrong abstentions in answerable queries.
3. **H3**: The evidence-aware gate balances the two better than prompting alone.
4. **H4**: The added reliability costs latency and peak memory.

## Methodology

- **Corpus**: 304 Persian Wikipedia articles (CC BY-SA 4.0; 845,029 words)
- **Retrieval**: BGE-M3 dense retrieval, k=5, cosine similarity
- **Generator**: Qwen2.5-1.5B-Instruct, Q4_K_M quantisation, Ollama 0.40.3
- **Metrics**: Unsupported-answer rate (UAR), abstention recall, answer coverage, answer accuracy (judge-validated), citation precision, peak VRAM, latency
- **Analysis**: Paired bootstrap intervals (10,000 resamples), percentile bootstraps (2,000 resamples) over questions, standard deviations across three seeds

## Experimental Results

| System | UAR ↓ | Abstention Recall ↑ | Coverage ↑ | Answer Acc. (n) | Citation Prec. (n) | Latency (s) | Peak VRAM (MiB) |
|--------|-------|---------------------|------------|-----------------|--------------------|-------------|-----------------|
| A: Baseline RAG | 99.6±0.6 | 0.4±0.6 | 100.0 | 94.4±4.0 (90) | 96.6±3.0 (20) | 0.95±0.10 | 1,477±137 |
| B: Prompted RAG | 89.6±0.6 | 10.4±0.6 | 95.9±4.2 | 93.0±0.3 (86) | 90.2±3.4 (29) | 0.91±0.02 | 1,317±130 |
| C: Evidence-aware RAG | 17.8 | 82.2 | 68.9 | 96.8±1.6 (62) | 93.5±5.8 (11) | 0.44±0.04 | n/a |

**Key findings**:
- H1 holds without qualification: A answers 269 of 270 IE questions (UAR 0.996±0.006)
- H2 holds weakly: B lowers UAR to 0.896±0.006 (+0.100 paired gain) at almost no coverage cost
- H3 holds and is large: C reaches 0.178 UAR at 0.689 coverage, +0.72 gain over B on IE items ([0.60,0.82], significant in every seed)
- H4 is **refuted**: neither latency nor peak memory rises; the gate's cost is coverage (28/90 answerable questions refused)
- The conflict feature receives zero weight (AUC 0.55); its ranking is at chance
- Prompt-only abstention is unstable: B's UAR is 0.896 here and 0.611 on another configuration of the same weights

## Limitations

1. **Dataset and gate share a lexical notion of evidence**: IE items require their answer terms to be absent, and the coverage component counts exactly that overlap, so the gate may capture the construction rule rather than sufficiency.
2. **Final gate is effectively coverage + consistency**: conflict evidence is not measured, and generalisation to another domain or language is untested.
3. **The judge is weak and its agreement unstable**: 87% (κ=0.73) on 30 items with three plausible wrong answers accepted, and 70% (κ=0.13) on another 30, so accuracy is an upper bound.
4. **Prompt behaviour is configuration-specific**: B's UAR is 0.896 here and 0.611 in the archived run of the same weights.
5. **C's scores were replayed, not recomputed**: the BGE-M3 checkpoint could not be downloaded; the gate was not re-fitted on fresh embeddings.
6. **No inter-annotator agreement**, out-of-corpus items are out of this corpus rather than false in the world, three seeds measure generator sampling only, and conflicting evidence is out of scope.

## Reproducibility

All data, scripts, and configurations required to reproduce the results are included in this repository:

- **Prediction files**: `results/predictions/evidence_aware_test_seed{1,2,3}.jsonl`
- **Recomputation script**: `revised/scripts/recompute.py` produces `results/recomputed.json` and `results/gate_ablation.json`
- **Gate ablation**: `revised/scripts/figures.py` generates `revised/figures/fig_risk.png` and `revised/figures/fig_errors.png`
- **LaTeX source**: `revised/paper_en.tex` → `revised/paper_en.pdf` (6 pages, IEEEtran)
- **Persian source**: `revised/fa_content.tex` + `revised/scripts/build_versions.py` → `revised/paper_fa.pdf` and `revised/paper_bilingual.pdf`
- **Changelog**: `revised/changelog.md` documents all 21 revisions
- **Numerical audit**: `revised/number_audit.md` verifies all table values against raw predictions
- **Consistency check**: `revised/consistency_check.md` reports cross-document number consistency
- **Frozen configuration**: τ*=0.75, weights (0.8, 0.2, 0.0), selected on development only, never re-tuned on test

### Reproducing the results

```bash
# 1. Install dependencies
pip install -r ../requirements.txt

# 2. Recompute from raw predictions
python revised/scripts/recompute.py

# 3. Generate figures
python revised/scripts/figures.py

# 4. Build Persian versions
python revised/scripts/build_versions.py

# 5. Compile PDFs
tectonic --keep-logs revised/paper_en.tex
tectonic --keep-logs revised/paper_fa.tex
tectonic --keep-logs revised/paper_bilingual.tex
```

## Citation

If you use this work, please cite:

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

## Repository Structure

```
revised/
├── paper_en.tex          # English source (6-page IEEE template)
├── paper_fa.tex          # Persian source
├── paper_bilingual.tex   # Bilingual source
├── fa_content.tex        # Persian blocks (62 blocks, 0–61)
├── paper_en.pdf          # English PDF (0 TUF chars, ready for submission)
├── paper_fa.pdf          # Persian PDF (6 minor TUF chars)
├── paper_bilingual.pdf   # Bilingual PDF (26 TUF chars, improved from 817)
├── changelog.md          # 21 revision entries
├── number_audit.md       # Numerical verification
├── final_audit_report.md # Comprehensive audit
├── consistency_check.md  # Cross-document consistency
├── results/
│   ├── recomputed.json   # Independent recomputation
│   └── gate_ablation.json # Ablation study with 5 variants + frozen τ*
├── figures/
│   ├── fig_risk.png      # Risk–coverage curve
│   └── fig_errors.png    # Error type counts pooled over 3 seeds
├── scripts/
│   ├── build_versions.py # numbers_ltr wrapper, SIZES, ATOMIC regexes
│   ├── recompute.py      # evaluate(), tune(), frozen grid search
│   └── figures.py        # error/cost VRAM plots
└── refs.bib              # 30 bibliography entries (22 cited)
```