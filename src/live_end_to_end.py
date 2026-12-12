"""Live end-to-end local run: Ollama BGE-M3 embeddings -> retrieval -> gate -> generation.

The archived Table I replays stored embeddings and gate scores.  This pipeline computes
every embedding with the locally installed Ollama model (``bge-m3:latest``, F16 GGUF,
CLS pooling, 1024 dims), computes every gate feature from those vectors, fits calibration
and weights on DEV only, and generates an answer for every TEST query the live gate
accepts.  It therefore measures what the archive could not: index build, per-query
encoding, search, feature computation, gate decision and generation in one process.

Scope, stated before any number is produced:

* Different embedding backend from the archive (Ollama/llama.cpp F16 GGUF versus the
  archived HuggingFace transformers FP32 run).  The run tests cross-backend stability of
  the decision, not byte-identical vector reproduction; agreement with the archived
  decisions is reported, never assumed.
* Human labels are never read or invented.  Judge verdicts are judge acceptance, not
  human-validated accuracy.
* Every output path is create-only and every historical input is hashed before and after
  the run.  ``python -m src.check_review_supplement`` re-verifies the archived files.

Run from revised/:
  python -m src.live_end_to_end --out results/live_e2e_2026-12-11_v1 [--judge] [--skip-generation]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import re
import statistics
import subprocess
import threading
import time
from pathlib import Path

import numpy as np
import yaml

from .local_validation import InstalledOllama, messages_for, verdict
from .measurement_fixes import ANS, IE, decision_metrics, gold_chunks, retrieval_metrics
from .review_supplement import ROOT, digest, jl, put_json
from .strict_lenient import bare_refusal
from .text_utils import term_coverage

CONFIG = yaml.safe_load((ROOT / "configs/config.yaml").read_text(encoding="utf-8"))
SENT = re.compile(r"(?<=[.؟!?؛])\s+")
CUES = [c.lower() for c in CONFIG["gate"]["conflict_cues"]]
ALPHA = CONFIG["gate"]["coverage"]["alpha"]
K = CONFIG["retrieval"]["k"]


# --------------------------------------------------------------------------- memory
class GpuSampler(threading.Thread):
    """Samples total GPU memory and this process's RSS; first sample is the baseline."""

    def __init__(self, interval: float = 1.0):
        super().__init__(daemon=True)
        self.interval = interval
        self.stop_event = threading.Event()
        self.samples: list[float | None] = []
        self.rss_peak = 0.0

    @staticmethod
    def _gpu_mb() -> float | None:
        try:
            out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used",
                                  "--format=csv,noheader,nounits"],
                                 capture_output=True, text=True, timeout=5).stdout.strip().splitlines()
            return float(out[0].strip().split()[0]) if out else None
        except Exception:
            return None

    def run(self):
        import psutil
        proc = psutil.Process()
        while not self.stop_event.is_set():
            self.samples.append(self._gpu_mb())
            self.rss_peak = max(self.rss_peak, proc.memory_info().rss / 2**20)
            self.stop_event.wait(self.interval)

    def stop(self) -> dict:
        self.stop_event.set()
        self.join(timeout=3)
        import psutil
        rss = psutil.Process().memory_info().rss / 2**20
        gpus = [v for v in self.samples if v is not None]
        base = {"gpu_present": bool(gpus),
                "process_rss_peak_mb": round(max(self.rss_peak, rss), 1),
                "gpu_samples": len(gpus)}
        if gpus:
            base.update({"gpu_baseline_mb": gpus[0], "gpu_peak_mb": max(gpus),
                         "gpu_delta_mb": round(max(gpus) - gpus[0], 1)})
        return base


def unload_all(client: InstalledOllama) -> list:
    """Unload only resident models; do not warm up installed but idle models."""
    tags = client.request("/api/tags").get("models", [])
    by_name = {m.get("name") or m.get("model"): m for m in tags}
    loaded = client.request("/api/ps").get("models", [])
    states = []
    for m in loaded:
        name = m.get("name") or m.get("model")
        identity = by_name.get(name, m)
        is_embedding = "embedding" in identity.get("capabilities", [])
        try:
            if is_embedding:
                client.request("/api/embed", {"model": name, "input": ["x"], "keep_alive": 0})
            else:
                client.request("/api/generate", {"model": name, "prompt": "", "stream": False,
                                                 "keep_alive": 0})
            states.append({"model": name, "unload": "ok"})
        except Exception as exc:
            states.append({"model": name, "unload": f"failed: {type(exc).__name__}"})
    time.sleep(2.0)
    return states


def unload_one(client: InstalledOllama, model: str, embedding: bool) -> dict:
    """Release one known resident model after its final use."""
    if embedding:
        client.request("/api/embed", {"model": model, "input": ["x"], "keep_alive": 0})
    else:
        client.request("/api/generate", {"model": model, "prompt": "", "stream": False,
                                         "keep_alive": 0})
    time.sleep(1.0)
    return {"model": model, "unload": "ok"}


# ------------------------------------------------------------------------ embeddings
class LocalEmbedder:
    """Ollama /api/embed for an already-installed model; refuses missing models."""

    def __init__(self, host: str, model: str):
        self.client = InstalledOllama(host, model)   # validates local host + installed model
        self.model = model

    def embed(self, texts: list[str], batch: int = 64, label: str = "") -> tuple[np.ndarray, dict]:
        vectors: list[list[float]] = []
        durations, loads, tokens = [], [], 0
        t_all = time.perf_counter()
        for start in range(0, len(texts), batch):
            body = {"model": self.model, "input": texts[start:start + batch]}
            t0 = time.perf_counter()
            resp = self.client.request("/api/embed", body)
            durations.append(time.perf_counter() - t0)
            vectors.extend(resp["embeddings"])
            loads.append(resp.get("load_duration", 0) or 0)
            tokens += resp.get("prompt_eval_count", 0) or 0
            if label and (start // batch) % 20 == 0:
                print(f"  embed {label}: {min(start + batch, len(texts))}/{len(texts)}", flush=True)
        x = np.asarray(vectors, dtype=np.float32)
        x /= np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)
        info = {"model": self.model, "n": len(texts), "dim": int(x.shape[1]),
                "wall_seconds": round(time.perf_counter() - t_all, 3),
                "request_seconds_total": round(sum(durations), 3),
                "load_duration_seconds_total": round(sum(loads) / 1e9, 3),
                "prompt_eval_tokens": tokens, "batch": batch, "l2_normalised": True}
        return x, info


# ---------------------------------------------------------------------------- gate
def raw_features(question: str, texts: list[str], chunk_vecs: np.ndarray,
                 query_vec: np.ndarray) -> dict:
    """Same arithmetic as the archived gate (src/evidence_gate.py), computed live."""
    sims = chunk_vecs @ query_vec
    relevance = float(sims.max())
    tcov, _ = term_coverage(question, " ".join(texts))
    if len(chunk_vecs) > 1:
        pairwise = chunk_vecs @ chunk_vecs.T
        consistency = float(pairwise[np.triu_indices(len(chunk_vecs), 1)].mean())
    else:
        consistency = 1.0
    sentences = [s for t in texts for s in SENT.split(t) if s.strip()]
    n_cue = sum(1 for s in sentences
                if any(re.search(rf"(^|\s){re.escape(c)}(\s|$|[،:؛])", s.lower()) for c in CUES))
    conflict = n_cue / max(len(sentences), 1)
    return {"relevance": round(relevance, 4), "term_coverage": round(tcov, 4),
            "consistency": round(consistency, 4), "conflict": round(conflict, 4),
            "coverage": round(ALPHA * relevance + (1 - ALPHA) * tcov, 4)}


def calibrate(feat: dict, calib: dict) -> dict:
    out = {}
    for key in ("coverage", "consistency", "conflict"):
        lo, hi = calib[key]["min"], calib[key]["max"]
        out[key] = (feat[key] - lo) / (hi - lo) if hi > lo else 0.0
    return out


def score(feat: dict, calib: dict, weights: tuple[float, float, float]) -> float:
    c = calibrate(feat, calib)
    w1, w2, w3 = weights
    return round(w1 * c["coverage"] + w2 * c["consistency"] - w3 * c["conflict"], 4)


def fit_gate(dev_features: list[dict], dev_labels: list[str]) -> tuple[dict, dict]:
    """DEV-only min-max calibration + weight/tau grid search (archived procedure)."""
    calib = {}
    for key in ("coverage", "consistency", "conflict"):
        vals = [f[key] for f in dev_features]
        calib[key] = {"min": round(float(min(vals)), 4), "max": round(float(max(vals)), 4)}
    labels = np.array([lab == IE for lab in dev_labels])
    default_w = (CONFIG["gate"]["w1"], CONFIG["gate"]["w2"], CONFIG["gate"]["w3"])
    best = None
    for w1 in CONFIG["gate"]["weight_grid"]:
        for w2 in CONFIG["gate"]["weight_grid"]:
            for w3 in CONFIG["gate"]["weight_grid"]:
                if abs(w1 + w2 + w3 - 1.0) > 1e-9:
                    continue
                scores = np.array([score(f, calib, (w1, w2, w3)) for f in dev_features])
                for tau in CONFIG["gate"]["tau_grid"]:
                    accept = scores >= tau
                    bacc = (accept[~labels].mean() + (~accept[labels]).mean()) / 2
                    dist = math.sqrt(sum((w - d) ** 2 for w, d in zip((w1, w2, w3), default_w)))
                    key = (-bacc, round(dist, 6), abs(tau - 0.5))
                    if best is None or key < best[0]:
                        best = (key, {"w1": w1, "w2": w2, "w3": w3, "tau": tau,
                                      "balanced_accuracy": round(float(bacc), 4),
                                      "n_dev": len(dev_features), "n_ie": int(labels.sum()),
                                      "n_answerable": int((~labels).sum())})
    tuned = best[1]
    tuned["objective"] = "balanced accuracy on DEV only"
    tuned["tie_break"] = "max BA, then closest to default weights (0.5,0.3,0.2), then tau closest to 0.5"
    tuned["fit_on"] = "dev"
    return calib, tuned


# ------------------------------------------------------------------------ retrieval
def topk(query_vec: np.ndarray, matrix: np.ndarray, chunk_ids: list[str], k: int) -> list[dict]:
    sims = matrix @ query_vec
    idx = np.argpartition(-sims, min(k, len(sims)) - 1)[:k]
    idx = idx[np.argsort(-sims[idx])]
    return [{"chunk_id": chunk_ids[i], "rank": r + 1, "score": round(float(sims[i]), 6)}
            for r, i in enumerate(idx)]


def gold_sets(dataset: list[dict], corpus: list[dict]) -> dict[str, dict[str, set]]:
    by_title: dict[str, list[dict]] = {}
    for c in corpus:
        by_title.setdefault(c["title"], []).append(c)
    out = {"span_gold": {}, "lexical_proxy": {}}
    for d in dataset:
        if d["label"] != ANS:
            continue
        docs = [c for title in d.get("gold_evidence", []) for c in by_title.get(title, [])]
        for definition in out:
            out[definition][d["id"]] = gold_chunks(d, docs, definition)
    return out


# ------------------------------------------------------------------------ generation
def generate_one(client: InstalledOllama, question: str, hits: list[dict], corpus_by_id: dict,
                 seed: int) -> dict:
    gen = CONFIG["generation"]
    options = {"temperature": gen["temperature"], "top_p": gen["top_p"], "top_k": gen["top_k"],
               "repeat_penalty": gen["repeat_penalty"], "num_predict": gen["max_tokens"],
               "num_ctx": CONFIG["models"]["generator"]["llama_cpp"]["n_ctx"], "seed": seed}
    messages = messages_for(question, hits, corpus_by_id, CONFIG)
    call = client.chat(messages, options)
    response = call["response"]
    return {"text": response["message"]["content"].strip(),
            "wall_seconds": call["http_wall_seconds"],
            "prompt_seconds": (response.get("prompt_eval_duration") or 0) / 1e9,
            "decode_seconds": (response.get("eval_duration") or 0) / 1e9,
            "prompt_tokens": response.get("prompt_eval_count"),
            "completion_tokens": response.get("eval_count"),
            "request": call["request"]}


def judge_one(client: InstalledOllama, dataset_row: dict, evidence: str, answer: str) -> dict:
    template = CONFIG["prompts"]["judge_answer_accuracy"]
    prompt = template.format(question=dataset_row["question"], gold_answer=dataset_row["gold_answer"],
                             evidence=evidence, answer=answer)
    options = {"temperature": CONFIG["models"]["judge"]["temperature"],
               "num_predict": CONFIG["models"]["judge"]["max_tokens"],
               "num_ctx": CONFIG["models"]["judge"]["llama_cpp"]["n_ctx"], "seed": 42}
    call = client.chat([{"role": "user", "content": prompt}], options)
    raw = call["response"]["message"]["content"].strip()
    return {"answer_correct": verdict(raw), "raw_verdict": raw,
            "wall_seconds": call["http_wall_seconds"], "request": call["request"]}


def pct(values: list[float], q: float) -> float | None:
    return round(float(np.percentile(values, q)), 4) if values else None


# ------------------------------------------------------------------------------ run
def run(args) -> dict:
    # Validate every model BEFORE creating the output directory: a missing model must
    # not leave an empty result folder behind.
    embedder = LocalEmbedder(args.host, args.embed_model)
    generator = None if args.skip_generation else InstalledOllama(args.host, args.generator_model)
    judge = InstalledOllama(args.host, args.judge_model) if args.judge else None

    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    started = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

    sources = [Path(__file__).resolve(), ROOT / "configs/config.yaml", ROOT / "data/processed/corpus.jsonl",
               ROOT / "data/splits/dev.jsonl", ROOT / "data/splits/test.jsonl",
               ROOT / "results/predictions/evidence_aware_test_seed1.jsonl",
               ROOT / "results/metrics/gate_calibration.json"]
    source_hashes = {str(p.relative_to(ROOT)).replace("\\", "/"): digest(p) for p in sources}

    unload_states = unload_all(embedder.client)
    sampler = GpuSampler()
    sampler.start()

    corpus = jl(ROOT / "data/processed/corpus.jsonl")
    dev = jl(ROOT / "data/splits/dev.jsonl")
    test = jl(ROOT / "data/splits/test.jsonl")
    corpus_by_id = {c["chunk_id"]: c for c in corpus}
    chunk_ids = [c["chunk_id"] for c in corpus]
    row_index = {cid: i for i, cid in enumerate(chunk_ids)}
    archived = {r["id"]: r for r in jl(ROOT / "results/predictions/evidence_aware_test_seed1.jsonl")}
    archived_calib = json.loads((ROOT / "results/metrics/gate_calibration.json").read_text(encoding="utf-8"))

    put_json(out / "protocol.json", {
        "started_utc": started,
        "scope": "live end-to-end: embeddings, retrieval, gate features, decisions, generation",
        "embedding_backend": "Ollama llama.cpp GGUF (F16, CLS pooling, 1024 dims); the archive "
                             "used HuggingFace transformers FP32 - cross-backend test, not "
                             "byte-identical vector reproduction",
        "human_labels_read": False, "dev_only_policy_fit": True,
        "end_to_end_C": not args.skip_generation,
        "judge_enabled": bool(args.judge),
        "source_sha256_before_run": source_hashes, "host": args.host,
        "unload_before_baseline": unload_states, "k": K, "alpha": ALPHA,
        "models": {role: client.identity for role, client in
                   [("embedding", embedder.client),
                    *([("generator", generator)] if generator else []),
                    *([("judge", judge)] if judge else [])]}})

    # --- index build (corpus embeddings) -------------------------------------
    t0 = time.perf_counter()
    corpus_matrix, corpus_info = embedder.embed([c["text"] for c in corpus], label="corpus")
    index_seconds = time.perf_counter() - t0
    np.save(out / "chunk_embeddings.npy", corpus_matrix)
    put_json(out / "embedding_corpus.json",
             {**corpus_info, "index_build_seconds": round(index_seconds, 2)})

    # --- DEV: retrieval, features, policy fit (never touches TEST) -----------
    dev_matrix, dev_info = embedder.embed([d["question"] for d in dev], label="dev")
    np.save(out / "dev_question_embeddings.npy", dev_matrix)
    dev_rows = []
    for i, d in enumerate(dev):
        hits = topk(dev_matrix[i], corpus_matrix, chunk_ids, K)
        vecs = corpus_matrix[[row_index[h["chunk_id"]] for h in hits]]
        texts = [corpus_by_id[h["chunk_id"]]["text"] for h in hits]
        dev_rows.append({"id": d["id"], "label": d["label"], "hits": hits,
                         "features": raw_features(d["question"], texts, vecs, dev_matrix[i])})
    calib, tuned = fit_gate([r["features"] for r in dev_rows], [r["label"] for r in dev_rows])
    with (out / "dev_gate_features.jsonl").open("x", encoding="utf-8") as stream:
        for r in dev_rows:
            s = score(r["features"], calib, (tuned["w1"], tuned["w2"], tuned["w3"]))
            stream.write(json.dumps({**r, "S": s, "passed": s >= tuned["tau"]},
                                    ensure_ascii=False) + "\n")
    put_json(out / "dev_fit.json", {"calibration": calib, "tuned": tuned})
    print(f"[dev] fit complete: {tuned}", flush=True)

    # --- TEST: per-query live encoding, retrieval, features, gate ------------
    weights = (tuned["w1"], tuned["w2"], tuned["w3"])
    archived_w = tuple(archived[test[0]["id"]]["gate"]["w"])
    archived_tau = archived[test[0]["id"]]["gate"]["tau"]
    if any(tuple(archived[d["id"]]["gate"]["w"]) != archived_w
           or archived[d["id"]]["gate"]["tau"] != archived_tau for d in test):
        raise ValueError("archived test gate policy is not constant across the split")
    gold = gold_sets(test, corpus)
    test_rows = []
    test_embedding_calls = []
    t_test = time.perf_counter()
    for i, d in enumerate(test):
        t0 = time.perf_counter()
        qvec, qinfo = embedder.embed([d["question"]])
        t_embed = time.perf_counter() - t0
        t0 = time.perf_counter()
        hits = topk(qvec[0], corpus_matrix, chunk_ids, K)
        t_search = time.perf_counter() - t0
        t0 = time.perf_counter()
        vecs = corpus_matrix[[row_index[h["chunk_id"]] for h in hits]]
        texts = [corpus_by_id[h["chunk_id"]]["text"] for h in hits]
        feat = raw_features(d["question"], texts, vecs, qvec[0])
        t_features = time.perf_counter() - t0
        t0 = time.perf_counter()
        s_fit = score(feat, calib, weights)
        s_arch = score(feat, archived_calib, archived_w)
        passed_fit, passed_arch = s_fit >= tuned["tau"], s_arch >= archived_tau
        t_gate = time.perf_counter() - t0
        test_rows.append({
            "id": d["id"], "label": d["label"], "domain": d["domain"],
            "ie_subtype": d.get("ie_subtype"), "question": d["question"], "hits": hits,
            "features": feat, "S_refit": s_fit, "passed_refit": passed_fit,
            "S_archived_policy": s_arch, "passed_archived_policy": passed_arch,
            "archived_gate_passed": bool(archived[d["id"]]["gate"]["passed"]),
            "archived_top5": [h["chunk_id"] for h in archived[d["id"]]["hits"]],
            "live_top5": [h["chunk_id"] for h in hits],
            "timing_s": {"embed_query": round(t_embed, 4), "search": round(t_search, 4),
                         "features": round(t_features, 4), "gate": round(t_gate, 4)},
            "query_prompt_eval_tokens": qinfo["prompt_eval_tokens"]})
        test_embedding_calls.append(qinfo)
        if (i + 1) % 30 == 0 or i + 1 == len(test):
            print(f"  test {i + 1}/{len(test)}  elapsed {time.perf_counter() - t_test:.0f}s", flush=True)
    print(f"[test] retrieval+gate done in {time.perf_counter() - t_test:.1f}s", flush=True)
    put_json(out / "embedding_queries.json", {
        "dev": dev_info,
        "test": {"model": args.embed_model, "n": len(test_embedding_calls),
                 "dim": int(dev_matrix.shape[1]),
                 "wall_seconds_total": round(sum(x["wall_seconds"] for x in test_embedding_calls), 3),
                 "request_seconds_total": round(sum(x["request_seconds_total"] for x in test_embedding_calls), 3),
                 "load_duration_seconds_total": round(sum(x["load_duration_seconds_total"]
                                                           for x in test_embedding_calls), 3),
                 "prompt_eval_tokens": sum(x["prompt_eval_tokens"] for x in test_embedding_calls),
                 "batch": 1, "l2_normalised": True}})

    # --- retrieval quality, live vs archived ---------------------------------
    retrieval_report = {}
    for split, rows, dataset in (("dev", dev_rows, dev), ("test", test_rows, test)):
        retrieval_report[split] = {definition: retrieval_metrics(rows, gold[definition] if split == "test"
                                  else gold_sets(dev, corpus)[definition])
                                   for definition in ("span_gold", "lexical_proxy")}
    archived_test_rows = [archived[d["id"]] for d in test]
    retrieval_report["test_archived"] = {
        definition: retrieval_metrics(archived_test_rows, gold[definition])
        for definition in ("span_gold", "lexical_proxy")}
    overlaps = [len(set(r["live_top5"]) & set(r["archived_top5"])) for r in test_rows]
    arch_rank = []
    for r in test_rows:
        pos = [i + 1 for i, cid in enumerate(r["live_top5"]) if cid == r["archived_top5"][0]]
        arch_rank.append(pos[0] if pos else None)
    retrieval_report["live_vs_archived_test"] = {
        "mean_overlap_at_5": round(sum(overlaps) / len(overlaps), 4),
        "identical_top5_lists": sum(o == K for o in overlaps),
        "archived_top1_in_live_top5": sum(p is not None for p in arch_rank),
        "archived_top1_live_rank_counts": {str(p): arch_rank.count(p) for p in sorted(set(arch_rank), key=lambda x: (x is None, x))}}
    put_json(out / "retrieval_metrics.json", retrieval_report)

    # --- decisions: live refit, live with archived policy, archived ----------
    def decisions(rows, passed_key, label_key="label"):
        sub = [{"label": r[label_key], "is_abstention": not r[passed_key]} for r in rows]
        return decision_metrics(sub)

    decision_report = {
        "live_refit_dev_fit": decisions(test_rows, "passed_refit"),
        "live_with_archived_policy": decisions(test_rows, "passed_archived_policy"),
        "archived_replayed": decisions(test_rows, "archived_gate_passed"),
        "agreement_refit_vs_archived": sum(r["passed_refit"] == r["archived_gate_passed"] for r in test_rows),
        "agreement_archived_policy_vs_archived": sum(r["passed_archived_policy"] == r["archived_gate_passed"] for r in test_rows),
        "n_test": len(test_rows),
        "note": "gate-level decisions; no human label is read or implied"}

    # Avoid retaining the 1024-d embedding model alongside generation/judge weights.
    unload_after_retrieval = unload_one(embedder.client, args.embed_model, embedding=True)
    put_json(out / "model_unload_after_retrieval.json", unload_after_retrieval)

    # --- generation + optional judge ----------------------------------------
    generation_report = {"enabled": generator is not None}
    if generator is not None:
        t_gen = time.perf_counter()
        predictions = []
        with (out / "predictions.jsonl").open("x", encoding="utf-8") as stream:
            for i, (d, r) in enumerate(zip(test, test_rows)):
                record = {"id": d["id"], "label": d["label"], "domain": d["domain"],
                          "question": d["question"], "hits": r["hits"],
                          "gate": {"S_refit": r["S_refit"], "passed": r["passed_refit"],
                                   "tau": tuned["tau"], "w": list(weights), "recomputed": True},
                          "retrieval_recomputed": True, "gate_features_recomputed": True,
                          "timing_s": dict(r["timing_s"])}
                if r["passed_refit"]:
                    t0 = time.perf_counter()
                    gen = generate_one(generator, d["question"], r["hits"], corpus_by_id, seed=args.seed)
                    record["generation_wall_seconds"] = round(time.perf_counter() - t0, 4)
                    record["output"] = gen["text"]
                    record["generation"] = {k: gen[k] for k in ("wall_seconds", "prompt_seconds",
                                                               "decode_seconds", "prompt_tokens",
                                                               "completion_tokens")}
                    record["generation_request"] = gen["request"]
                    record["strict_text_abstention"] = bare_refusal(gen["text"])
                    record["evidence"] = " ".join(corpus_by_id[h["chunk_id"]]["text"] for h in r["hits"])
                else:
                    record["output"] = CONFIG["prompts"]["abstention_text_system_c"]
                    record["generation"] = None
                    record["strict_text_abstention"] = True
                record["latency_total_seconds"] = round(
                    sum(r["timing_s"].values()) + (record.get("generation_wall_seconds") or 0), 4)
                predictions.append(record)
                stream.write(json.dumps({k: v for k, v in record.items() if k != "evidence"},
                                        ensure_ascii=False) + "\n")
                if (i + 1) % 30 == 0 or i + 1 == len(test):
                    print(f"  generate {i + 1}/{len(test)}  calls="
                          f"{sum(p['generation'] is not None for p in predictions)}", flush=True)
        answered = [p for p in predictions if p["generation"] is not None]
        strict_rows = [{"label": p["label"], "is_abstention": p["strict_text_abstention"]}
                       for p in predictions]
        generation_report.update({
            "generation_calls": len(answered),
            "wall_seconds_total": round(time.perf_counter() - t_gen, 1),
            "gate_level": decision_report["live_refit_dev_fit"],
            "strict_text_rule": decision_metrics(strict_rows),
            "strict_refusals_among_generated": sum(p["strict_text_abstention"] for p in answered),
            "per_query_total_s": {"mean": round(statistics.mean(
                                      p["latency_total_seconds"] for p in predictions), 4),
                                  "p50": pct([p["latency_total_seconds"] for p in predictions], 50),
                                  "p95": pct([p["latency_total_seconds"] for p in predictions], 95),
                                  "max": round(max(p["latency_total_seconds"] for p in predictions), 4)},
            "generation_only_s": {"mean": round(statistics.mean(
                                          p["generation_wall_seconds"] for p in answered), 4)
                                  if answered else None,
                                  "p50": pct([p["generation_wall_seconds"] for p in answered], 50),
                                  "p95": pct([p["generation_wall_seconds"] for p in answered], 95)},
            "end_to_end_C": True})
        if judge is not None:
            if judge.model != generator.model:
                unload_after_generation = unload_one(generator, generator.model, embedding=False)
                put_json(out / "model_unload_after_generation.json", unload_after_generation)
            answered_answerable = [p for p in answered if p["label"] == ANS]
            verdicts = []
            t_j = time.perf_counter()
            for p in answered_answerable:
                j = judge_one(judge, next(d for d in test if d["id"] == p["id"]),
                              p["evidence"], p["output"])
                p["judge"] = j
                verdicts.append(j)
            generation_report["judge"] = {
                "model": judge.model, "n": len(verdicts),
                "valid": sum(v["answer_correct"] is not None for v in verdicts),
                "acceptance_rate": round(sum(v["answer_correct"] == 1 for v in verdicts)
                                         / max(sum(v["answer_correct"] is not None for v in verdicts), 1), 4),
                "wall_seconds_total": round(time.perf_counter() - t_j, 1),
                "warning": "judge acceptance, not human-validated accuracy"}
            with (out / "judge_verdicts.jsonl").open("x", encoding="utf-8") as stream:
                for p in answered_answerable:
                    stream.write(json.dumps({"id": p["id"], **p["judge"]},
                                            ensure_ascii=False) + "\n")
        # rewrite predictions with judge fields included
        with (out / "predictions.jsonl").open("w", encoding="utf-8") as stream:
            for p in predictions:
                stream.write(json.dumps({k: v for k, v in p.items() if k != "evidence"},
                                        ensure_ascii=False) + "\n")

    # --- memory, model residency, integrity ---------------------------------
    memory = sampler.stop()
    try:
        residency = embedder.client.request("/api/ps")
    except Exception as exc:
        residency = {"error": str(exc)}
    put_json(out / "model_residency_end.json", residency)

    source_hashes_after = {name: digest(ROOT / name) for name in source_hashes}
    changed = [name for name in source_hashes if source_hashes_after[name] != source_hashes[name]]
    if changed:
        raise RuntimeError(f"historical inputs changed during the live run: {changed}")

    timings = [r["timing_s"] for r in test_rows]
    summary = {
        "started_utc": started, "finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "models": {"embedding": embedder.model,
                   "generator": None if generator is None else generator.model,
                   "judge": None if judge is None else judge.model},
        "index_build_seconds": round(index_seconds, 2),
        "corpus_chunks": len(corpus), "dev_items": len(dev), "test_items": len(test),
        "per_query_live_s": {
            "embed_query_mean": round(sum(t["embed_query"] for t in timings) / len(timings), 4),
            "search_mean": round(sum(t["search"] for t in timings) / len(timings), 4),
            "features_mean": round(sum(t["features"] for t in timings) / len(timings), 4),
            "gate_mean": round(sum(t["gate"] for t in timings) / len(timings), 4)},
        "dev_fit": tuned, "calibration": calib,
        "retrieval": retrieval_report, "decisions": decision_report,
        "generation": generation_report, "memory": memory,
        "historical_inputs_unchanged": True,
        "not_claimed": ["human-validated accuracy", "byte-identical embeddings vs the archive",
                        "independent-human inter-annotator agreement"]}
    put_json(out / "summary.json", summary)
    put_json(out / "protocol_after.json", {"source_sha256_after_run": source_hashes_after,
                                           "historical_inputs_unchanged": True})
    print(json.dumps({k: summary[k] for k in ("index_build_seconds", "per_query_live_s",
                                              "dev_fit", "memory")}, indent=2, ensure_ascii=False),
          flush=True)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", required=True, type=Path, help="create-only output directory")
    parser.add_argument("--host", default="http://127.0.0.1:11434")
    parser.add_argument("--embed-model", default="bge-m3:latest")
    parser.add_argument("--generator-model", default=CONFIG["models"]["generator"]["ollama"]["model"])
    parser.add_argument("--judge-model", default=CONFIG["models"]["judge"]["ollama"]["model"])
    parser.add_argument("--seed", type=int, default=1, choices=(1, 2, 3))
    parser.add_argument("--judge", action="store_true", help="judge answered answerable outputs")
    parser.add_argument("--skip-generation", action="store_true",
                        help="retrieval + gate only (no generator calls)")
    args = parser.parse_args()
    run(args)


if __name__ == "__main__":
    main()
