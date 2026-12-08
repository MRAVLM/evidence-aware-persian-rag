# Limitations and future work

Every statement here is tied to a file in the repository; nothing is projected.

## L1. The prompt's behaviour depends on the configuration, and we cannot say on what

*What happened:* the same weights, prompts and corpus were run twice on different stacks.

| run | stack | seed | B: UAR | B: coverage | C: UAR |
| --- | --- | --- | --- | --- | --- |
| archived (`results/_archive_cpu_llamacpp/`) | Q4_0, llama.cpp, 2 CPU cores, 3.9 GB RAM | 1 | 0.611 | 0.689 | 0.178 |
| reported (`results/predictions/*_test_seed{1,2,3}.jsonl`) | Q4_K_M, Ollama 0.40.3, RTX 4060 8 GB | 1, 2, 3 | 0.896 ± 0.006 | 0.959 ± 0.042 | 0.178 |

B's abstention rate differs by 28 points between the two stacks, and its decisions move with the seed on
both (41 % of items on the CPU run, 12 % on the GPU run; `results/metrics/seed_variance_test.json`). The gate's
rate is identical (0.178) because the gate is computed from the retrieved evidence and never reads the
generator's output.

*Consequence:* the paper cannot claim "prompting reduces unsupported answers by x". It reports the number for
the configuration it measured, and reports the other configuration as evidence of instability. Quantisation,
runtime (llama.cpp vs Ollama/CUDA) and machine differ jointly, so the cause is not identified.

*To finish:* a crossed design — the same quantisations on the same runtime, and the same runtime on both
machines — would separate them. Commands: `ollama pull` the Q4_0 GGUF as a second tag, or rebuild llama.cpp
with CUDA and rerun `bash scripts/run_test_seeds.sh`.

## L2. The judge is weak, and its own agreement is unstable

The answer-accuracy judge is the same 1.5B model as the generator, in a different role (`config.yaml` →
`models.judge`, temperature 0, ≤6 tokens). Blind 30-item samples were re-adjudicated independently:

| run | agreement | Cohen's κ | errors accepted by the judge | source |
| --- | --- | --- | --- | --- |
| reported (GPU, seed 1) | 26/30 = 87 % | 0.73 | 3 (wrong year, wrong founding years, wrong architect) | `reports/test_judge_validation_sample.json`, `reports/test_manual_validation.json`, `results/metrics/judge_agreement_test.json` |
| archived (CPU, seed 1) | 21/30 = 70 % | 0.13 | 6 | same files, archived copies in `results/_archive_cpu_llamacpp/` |

So Answer Accuracy is an upper bound, and differences of a few points between systems (B 0.930 vs C 0.968) are
not a ranking. The two validations disagree with each other, which is itself the finding: a 1.5B judge at 30
items cannot be calibrated.

*Also:* the adjudicator is a larger language model driven through an agent, **not a human annotator**.

*To finish:* 100+ items adjudicated by two humans, with an inter-annotator κ; or a substantially stronger judge
with its own validation on the same items.

## L3. C's gate scores were replayed, not recomputed end-to-end

`S` is a function of the question, the chunk texts and the chunk embeddings only. The BGE-M3 checkpoint
(2.3 GB) could not be re-downloaded on this machine (ModelScope unreachable, Hugging Face ~0.7 MB/s and two
attempts stalled at 0 bytes), so the corpus could not be re-embedded and the gate could not be recomputed from
scratch. C's runs replay the frozen per-item scores of the archived configuration on each seed's retrieved
evidence; the replay path was verified to reproduce **180/180** archived values exactly before use, and every
C prediction carries `"replayed": true` with its `replay_source`.

*Consequence:* gate *decisions* are exact for the stored evidence; the *feature extraction* was not re-executed
on this machine. Retrieval itself is unchanged and shared by A, B and C.

*To finish:* fetch the embeddings model (`python scripts/download_models.py`, or
`python scripts/download_from_hf.py --only bge-m3` when ModelScope is unreachable), then
`python -m src.retrieval build-index` and `python -m src.main gate-scores --name test --seed 1,2,3`, which writes
fresh `gate_scores_*.jsonl` for the same prompts.

## L4. One annotator, one corpus, two query classes

* Single annotator for all 300 items (assisted by scripted checks: verbatim-span test, corpus-wide absent-term
  screen, retrieval-based label audit that replaced 5 items — `reports/ie_label_audit.json`). No
  inter-annotator agreement can be reported.
* Corpus = 304 Persian Wikipedia articles. "Out of corpus" IE questions are absent from *this* corpus; the label
  does not assert that the question is false in the world.
* Only `answerable` and `insufficient_evidence` are studied. **Conflicting evidence was deliberately excluded**
  in v1 and appears only as future work.
* Three seeds measure the variance of the generator's sampling, not the variance of the corpus or of the labels.

## L5. Negative results that shaped the design (report, do not hide)

1. **The conflict feature carries no signal.** The dev grid search chose `w3 = 0`
   (`results/metrics/gate_tuned_dev_frozen.json`); its dev AUC for the IE class is 0.45 (chance) against 0.91
   for coverage in the sufficiency direction. A cue-based conflict measure is not usable at this scale.
2. **Retrieval is saturated** (chunk Recall@5 = 1.00 on the test split, `retrieval_test.json`), so this study
   cannot say anything about retrieval failure — the error class is empty, not omitted.
3. **Prompt-only abstention is unstable** across seeds and runtimes (L1), while the gate is deterministic.
4. **The gate's remaining errors are concentrated** in `partial_coverage` IE items (residual UAR 0.407 vs
   0.037 for out-of-corpus): half-answered compound questions still look sufficient.
5. **The gate is conservative at its frozen τ*:** it refuses 31 % of answerable questions. At the prompt's
   coverage its UAR is 0.51 rather than 0.178, so the operating point, not the score, sets the trade-off.

## Future work

1. **Conflicting-evidence class** (excluded from v1): two documents that support different answers. Requires a
   conflict signal that works — the cue-based feature failed here (L5.1) — e.g. an NLI cross-encoder over
   chunk pairs, still inspectable and still local.
2. **Learn the sufficiency score** (small logistic regression or gradient-boosted model on the three features
   plus question type) instead of hand-set weights, validated on dev only.
3. **Multi-hop / partial-coverage handling**: decompose compound questions before the gate; the subtype
   analysis says this is where the gate fails.
4. **Threshold transfer**: does τ* = 0.75 calibrated on this corpus survive a corpus from another domain?
   Risk–coverage analysis makes the answer measurable without retuning per deployment.
5. **Disentangle quantisation from runtime** (L1) and repeat on a larger local generator (Qwen2.5-3B/7B
   Q4_K_M fits 8 GB): does the prompt's instability shrink, and does the gate's advantage persist?
6. **Human-validated judge** (L2) and a re-embedding of the corpus so the gate is recomputed rather than
   replayed (L3).
