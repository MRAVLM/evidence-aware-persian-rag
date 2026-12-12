"""Opt-in local checks using ONLY models already installed in Ollama.

No pull, package installation, network download, historical-output overwrite, or
claim of end-to-end retrieval is made. Commands write create-only directories.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

from .review_supplement import DEFAULT_OUT, ROOT, digest, indexed, jl, put_json
from .strict_lenient import bare_refusal


class InstalledOllama:
    def __init__(self, host, model):
        url = urllib.parse.urlsplit(host)
        if url.scheme != "http" or url.hostname not in ("localhost", "127.0.0.1", "::1") or url.username:
            raise ValueError("only local Ollama HTTP endpoints are allowed")
        self.host, self.model = host.rstrip("/"), model
        tags = self.request("/api/tags")
        matches = [m for m in tags.get("models", []) if model in (m.get("name"), m.get("model"))]
        if len(matches) != 1:
            raise ValueError(f"Model {model!r} is not installed; refusing to download or substitute it")
        self.identity = matches[0]
        self.version = self.request("/api/version")

    def request(self, path, body=None):
        data = None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
        request = urllib.request.Request(self.host + path, data=data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=300) as response:
            result = json.load(response)
        if result.get("error"):
            raise RuntimeError(result["error"])
        return result

    def chat(self, messages, options):
        payload = {"model": self.model, "messages": messages, "options": options, "stream": False}
        start = time.perf_counter()
        response = self.request("/api/chat", payload)
        seconds = time.perf_counter() - start
        if not response.get("done"):
            raise RuntimeError("Ollama did not finish the response")
        return {"request": payload, "response": response, "http_wall_seconds": seconds}


def verdict(text):
    # No substring match: 'نادرست' must not be mistaken for 'درست'.
    text = re.sub(r"^[\s«»\"'`]+|[\s«»\"'`.،:;!]+$", "", text)
    return {"درست": 1, "غلط": 0, "نادرست": 0}.get(text)


def messages_for(question, hits, corpus, config):
    prompts = config["prompts"]
    docs = "\n\n".join(prompts["doc_template"].format(i=i + 1, text=corpus[h["chunk_id"]]["text"])
                         for i, h in enumerate(hits))
    return [{"role": "system", "content": prompts["context_system"].format(docs=docs)},
            {"role": "user", "content": prompts["baseline_system_a"].format(question=question)}]


def policy_pass(row):
    g = row["gate"]
    # Use the recorded score exactly; the archived components were rounded separately.
    passed = g["S"] >= g["tau"]
    if passed != g["passed"]:
        raise ValueError(f"stored gate decision mismatch for {row['id']}")
    return passed


def generate(client, out, seed):
    """Actually call the generator on every passed query; replay only retrieval/gate."""
    config_path = ROOT / "configs/config.yaml"
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    if client.model != config["models"]["generator"]["ollama"]["model"]:
        raise ValueError("fresh C check must use the configured generator, not a substituted model")
    data_path = ROOT / "data/splits/test.jsonl"
    gate_path = ROOT / "results/predictions/evidence_aware_test_seed1.jsonl"
    baseline_path = ROOT / f"results/predictions/baseline_test_seed{seed}.jsonl"
    corpus_path = ROOT / "data/processed/corpus.jsonl"
    gates = indexed(jl(gate_path))
    data = jl(data_path)
    baseline = indexed(jl(baseline_path))
    corpus = indexed([{**r, "id": r["chunk_id"]} for r in jl(corpus_path)])
    if set(gates) != {d["id"] for d in data} or set(baseline) != set(gates):
        raise ValueError("dataset, gate and baseline IDs differ")
    gen = config["generation"]
    options = {"temperature": gen["temperature"], "top_p": gen["top_p"], "top_k": gen["top_k"],
               "repeat_penalty": gen["repeat_penalty"], "num_predict": gen["max_tokens"],
               "num_ctx": config["models"]["generator"]["llama_cpp"]["n_ctx"], "seed": seed}
    # Match the historical Ollama implementation: it did not forward stop_sequences.
    protocol = {"scope": "fresh generation after frozen retrieval and REPLAYED full-gate scores",
        "end_to_end_C": False, "retrieval_recomputed": False, "gate_features_recomputed": False,
        "generation_reused": False, "latency_scope": "gate lookup, prompt assembly, local HTTP generation and text rule; excludes retrieval/encoding and file loading",
        "memory_measured": False, "options": options, "stop_sequences": "not sent, matching historical Ollama branch",
        "source_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): digest(p)
                          for p in (config_path, data_path, gate_path, baseline_path, corpus_path)},
        "warmup": "one generated token before measurement; load excluded"}
    put_json(out / "protocol.json", protocol)
    warmup = client.chat([{"role": "user", "content": "سلام"}], {**options, "num_predict": 1})
    put_json(out / "warmup.json", warmup)
    predictions = []
    with (out / "predictions.jsonl").open("x", encoding="utf-8") as stream:
        for n, d in enumerate(data, 1):
            start = time.perf_counter()
            g = gates[d["id"]]
            passed = policy_pass(g)
            call = None
            if passed:
                messages = messages_for(d["question"], g["hits"], corpus, config)
                call = client.chat(messages, options)
                text = call["response"]["message"]["content"].strip()
            else:
                text = config["prompts"]["abstention_text_system_c"]
            abstained = bare_refusal(text)
            seconds = time.perf_counter() - start
            row = {"id": d["id"], "label": d["label"], "seed": seed, "gate_passed": passed,
                   "gate_scores_replayed": True, "retrieval_frozen": True, "generation_executed": passed,
                   "generation_reused": False, "output": text, "strict_text_abstention": abstained,
                   "post_retrieval_seconds": seconds, "ollama_call": call,
                   "exact_match_archived_A": text == baseline[d["id"]]["output"] if passed else None}
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            stream.flush()
            predictions.append(row)
            if n % 30 == 0 or n == len(data):
                print(f"fresh C generation: {n}/{len(data)}, actual calls={sum(r['generation_executed'] for r in predictions)}", flush=True)
    by_label = {}
    for label in ("answerable", "insufficient_evidence"):
        rows = [r for r in predictions if r["label"] == label]
        by_label[label] = {"n": len(rows), "gate_accepted": sum(r["gate_passed"] for r in rows),
            "strict_text_answered": sum(not r["strict_text_abstention"] for r in rows)}
    accepted = [r for r in predictions if r["gate_passed"]]
    summary = {"n": len(predictions), "actual_generation_calls": len(accepted),
        "exact_match_archived_A": sum(r["exact_match_archived_A"] for r in accepted),
        "by_label": by_label, "end_to_end_C": False, "gate_features_recomputed": False,
        "post_retrieval_mean_seconds": float(np_mean([r["post_retrieval_seconds"] for r in predictions])),
        "passed_mean_seconds": float(np_mean([r["post_retrieval_seconds"] for r in accepted])),
        "not_evidence_for_H4": "no live retrieval/embedding, feature computation or total-stack memory measurement"}
    put_json(out / "summary.json", summary)
    print(json.dumps(summary, indent=2), flush=True)


def np_mean(values):
    return sum(values) / len(values) if values else None


def judge(client, out, package):
    config = yaml.safe_load((ROOT / "configs/config.yaml").read_text(encoding="utf-8"))
    sheet_path = package / "human_review/judge_coder1.csv"
    with sheet_path.open(encoding="utf-8-sig", newline="") as stream:
        sheet = list(csv.DictReader(stream))
    template = config["prompts"]["judge_answer_accuracy"]
    options = {"temperature": 0.0, "num_predict": 6, "num_ctx": 4096, "seed": 42,
               "top_p": 0.9, "top_k": 40, "repeat_penalty": 1.1}
    put_json(out / "protocol.json", {"scope": "masked second-model sensitivity, NOT human validation",
        "same_family_as_generator": True, "sample_design": json.loads((package / "human_review/sample_design.json").read_text(encoding="utf-8")),
        "sheet_sha256": digest(sheet_path), "template": template, "options": options,
        "sample_selection_uses_archived_verdict": False, "model_sees_archived_verdict_or_identity": False})
    results = []
    with (out / "verdicts.jsonl").open("x", encoding="utf-8") as stream:
        for n, row in enumerate(sheet, 1):
            prompt = template.format(question=row["question"], gold_answer=row["reference_answer"],
                                     evidence=row["reference_evidence"], answer=row["system_answer"])
            call = client.chat([{"role": "user", "content": prompt}], options)
            raw = call["response"]["message"]["content"].strip()
            result = {"sample_id": row["sample_id"], "answer_correct": verdict(raw), "raw_verdict": raw, "ollama_call": call}
            stream.write(json.dumps(result, ensure_ascii=False) + "\n")
            stream.flush()
            results.append(result)
            if n % 10 == 0 or n == len(sheet):
                print(f"masked second-model check: {n}/{len(sheet)}", flush=True)
    # Only after all model calls finish is the private key read for comparison.
    private = {r["sample_id"]: r for r in json.loads((package / "private_do_not_share_with_coders/judge_key.json").read_text(encoding="utf-8"))}
    valid = [r for r in results if r["answer_correct"] is not None]
    a = [private[r["sample_id"]]["archived_verdict"] for r in valid]
    b = [r["answer_correct"] for r in valid]
    agreement = np_mean([x == y for x, y in zip(a, b)])
    pa, pb = np_mean(a), np_mean(b)
    chance = pa * pb + (1 - pa) * (1 - pb) if a else None
    kappa = (agreement - chance) / (1 - chance) if chance is not None and chance < 1 else None
    summary = {"n_sampled": len(results), "n_valid": len(valid), "invalid": len(results) - len(valid),
        "agreement": agreement, "cohen_kappa": kappa, "archived_accept_rate": pa, "second_model_accept_rate": pb,
        "confusion": {f"{x}{y}": sum(u == x and v == y for u, v in zip(a, b)) for x in (0, 1) for y in (0, 1)},
        "disagreements": [{"sample_id": r["sample_id"], "archived": private[r["sample_id"]]["archived_verdict"],
                           "second_model": r["answer_correct"]} for r in valid if private[r["sample_id"]]["archived_verdict"] != r["answer_correct"]],
        "human_validation": False, "warning": "Neither model is ground truth; same-family agreement does not validate accuracy or replace human annotations."}
    put_json(out / "summary.json", summary)
    print(json.dumps(summary, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("generate", "judge"))
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--host", default="http://127.0.0.1:11434")
    parser.add_argument("--model", required=True)
    parser.add_argument("--seed", type=int, choices=(1, 2, 3), default=1)
    parser.add_argument("--package", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    client = InstalledOllama(args.host, args.model)  # refuse missing model BEFORE any output
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    put_json(out / "run_identity.json", {"started_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "model": client.identity, "ollama_version": client.version, "host": args.host,
        "source_sha256": digest(Path(__file__)), "command": args.command})
    if args.command == "generate":
        generate(client, out, args.seed)
    else:
        judge(client, out, args.package.resolve())


if __name__ == "__main__":
    main()
