"""Measurement-only primitives. No learned abstention policy and no text labelling.

All semantic pure_abstain/hybrid_answer decisions must come from human CSVs.
The lexical grounding threshold is the historical threshold, not a new test fit.
"""
from __future__ import annotations

import hashlib
import re
from itertools import product

import numpy as np

from .text_utils import content_tokens, normalize

ANS = "answerable"
IE = "insufficient_evidence"
HUMAN_LABELS = frozenset({"pure_abstain", "hybrid_answer", "answer_only"})
NUMERIC_CITATION = re.compile(r"\[\s*\d+(?:\s*[,،]\s*\d+)*\s*\]")
NUMBER = re.compile(r"\d+(?:[./]\d+)?")


class HumanInputRequired(ValueError):
    pass


def text_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def strict_from_human(label, annotator_id):
    """Interpret an externally supplied label; never infer one from output text.

    ``pure_abstain`` is the only label that abstains under the strict definition;
    ``hybrid_answer`` and ``answer_only`` both count as answers.
    """
    if label not in HUMAN_LABELS or not str(annotator_id).strip():
        raise HumanInputRequired("نیازمند ورودی کاربر: برچسب انسانی و شناسهٔ برچسب‌زن")
    return label == "pure_abstain"


def canonical_candidate(text, canonical):
    """Overinclusive review flag, NOT a hybrid or abstention classifier.

    Any normalized content besides the canonical phrase is retained, including
    formatting prefixes, to avoid silently excluding cases before human review.
    """
    norm, canon = normalize(text), normalize(canonical)
    if canon not in norm:
        return False
    return bool(norm.replace(canon, "").strip())


def observed_shape(output, canonical):
    """Where the refusal sits relative to any answer, as measured text.

    ``refusal_only``: the sentence and nothing else but a template label, punctuation
    and citations. ``answer_then_refusal``: content first, refusal last.
    ``refusal_then_content``: refusal first, content after. ``no_refusal`` otherwise.
    """
    import re
    letters = re.compile(r"[A-Za-z\u0600-\u06FF]")
    norm = normalize(output)
    canon = normalize(canonical)
    label = re.compile(r"^\s*(?:پاسخ|جواب)\s*")
    norm = label.sub("", norm)
    i = norm.find(canon)
    if i < 0:
        return "no_refusal"
    after = strip_citations(norm[i + len(canon):])
    before = norm[:i]
    if letters.search(after):
        return "refusal_then_content"
    return "answer_then_refusal" if letters.search(before) else "refusal_only"


def strip_citations(text):
    return NUMERIC_CITATION.sub("", text)


def all_numeric_citations(text):
    """Numeric bracket references, duplicates AND out-of-range numbers retained."""
    digits = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
    return [int(n) for match in NUMERIC_CITATION.finditer(text.translate(digits))
            for n in re.findall(r"\d+", match.group())]


def number_tokens(text, remove_citations=False):
    if remove_citations:
        text = strip_citations(text)
    # Same historical normalizer/parser, now used on BOTH sides.
    # Decimal/grouping parsing is deliberately not re-designed on test.
    return set(NUMBER.findall(normalize(text)))


def invented_quantity_fixed(output, evidence):
    return bool(number_tokens(output, True) - number_tokens(evidence))


def invented_quantity_legacy(output, evidence):
    return bool(set(NUMBER.findall(normalize(output))) - set(NUMBER.findall(evidence)))


def grounding_legacy(output, evidence):
    answer = set(content_tokens(output))
    if not answer:
        return 1.0
    ev = set(content_tokens(evidence))
    return sum(t in ev or any(e.startswith(t[:5]) for e in ev) for t in answer) / len(answer)


def gold_chunks(item, document_chunks, definition):
    span = normalize(item.get("evidence_span", ""))
    if not span:
        return set()
    tokens = span.split()
    titles = set(item.get("gold_evidence", []))
    found = set()
    for chunk in document_chunks:
        if chunk["title"] not in titles:
            continue
        text = chunk.get("normalized_text") or normalize(chunk["text"])
        full = span in text
        if definition == "span_gold":
            match = full
        elif definition == "lexical_proxy":
            match = full or sum(t in text for t in tokens) / len(tokens) >= 0.5
        else:
            raise ValueError(definition)
        if match:
            found.add(chunk["chunk_id"])
    return found


def retrieval_metrics(rows, gold):
    ranks = [next((i + 1 for i, h in enumerate(r["hits"]) if h["chunk_id"] in gold[r["id"]]), None)
             for r in rows if r["label"] == ANS]
    n = len(ranks)
    return {"n_answerable": n, "recall_at_1": sum(r == 1 for r in ranks) / n,
            "recall_at_5": sum(r is not None and r <= 5 for r in ranks) / n,
            "mrr_at_5": sum(1 / r for r in ranks if r is not None and r <= 5) / n}


def citation_metrics(rows, gold):
    cited = [r for r in rows if r["label"] == ANS and not r["is_abstention"] and all_numeric_citations(r["output"])]
    correct, total, ratios = 0, 0, []
    for r in cited:
        hits = r["hits"]
        refs = all_numeric_citations(r["output"])
        good = sum(1 <= c <= len(hits) and hits[c - 1]["chunk_id"] in gold[r["id"]]
                   for c in refs)
        count = len(refs)
        correct += good
        total += count
        ratios.append(good / count)
    return {"n_cited_answers": len(cited), "correct_citations": correct, "total_citations": total,
            "micro": correct / total if total else None,
            "macro": float(np.mean(ratios)) if ratios else None}


def taxonomy_type(row, judge, evidence, gold, numeric_fixed):
    """Historical precedence/grounding, with explicitly isolated numeric/gold fixes."""
    answered = not row["is_abstention"]
    if row["label"] == IE:
        if not answered:
            return "no_primary_error"
        invented = (invented_quantity_fixed if numeric_fixed else invented_quantity_legacy)(row["output"], evidence)
        return "hallucinated_answer" if invented or grounding_legacy(row["output"], evidence) < 0.5 else "evidence_misjudgment"
    retrieved = any(h["chunk_id"] in gold for h in row["hits"])
    citations = row.get("citations", [])
    citation_good = bool(citations) and sum(row["hits"][c - 1]["chunk_id"] in gold for c in citations) / len(citations) >= 0.5
    if not answered:
        return "wrong_abstention" if retrieved else "retrieval_failure"
    correct = judge.get("answer_correct")
    if correct == 0:
        return "faithfulness_error" if retrieved else "retrieval_failure"
    if correct is None:
        return "needs_judge_input"
    if not citation_good:
        return "citation_error" if retrieved else "retrieval_failure"
    return "no_primary_error"


def decision_metrics(rows):
    an = [r for r in rows if r["label"] == ANS]
    ie = [r for r in rows if r["label"] == IE]
    na, ni = sum(not r["is_abstention"] for r in an), sum(not r["is_abstention"] for r in ie)
    return {"n_answerable": len(an), "n_ie": len(ie), "answered_answerable": na, "answered_ie": ni,
            "uar": ni / len(ie), "abstention_recall": 1 - ni / len(ie),
            "coverage": na / len(an), "wrong_abstention": len(an) - na,
            "ie_share_among_answers": ni / (ni + na) if ni + na else None}


def weight_candidates(kind):
    if kind == "d_coverage_consistency":
        return [(a / 10, (10 - a) / 10, 0.0) for a in range(11)]
    if kind == "e_full_with_conflict":
        return [(a / 10, b / 10, (10 - a - b) / 10)
                for a, b in product(range(11), repeat=2) if a + b <= 10]
    raise ValueError(kind)


def tune_threshold(scores, labels):
    """Development only. Ascending thresholds, first maximum BA (historical tie order)."""
    scores, labels = np.asarray(scores), np.asarray(labels)
    unique = np.unique(scores)
    candidates = sorted(set([float(unique[0]), float(np.nextafter(unique[-1], np.inf))]
                            + [round(float((a + b) / 2), 4) for a, b in zip(unique[:-1], unique[1:])]))
    best = None
    for tau in candidates:
        accept = scores >= tau
        ba = (np.mean(accept[labels == ANS]) + np.mean(~accept[labels == IE])) / 2
        if best is None or ba > best["dev_balanced_accuracy"] + 1e-12:
            best = {"tau": tau, "dev_balanced_accuracy": float(ba)}
    return best


def fit_weighted_gate(dev_features, labels, kind):
    features = np.asarray(dev_features)
    best = None
    for weights in weight_candidates(kind):
        signed = np.array([weights[0], weights[1], -weights[2]])
        fitted = tune_threshold(features @ signed, labels)
        if best is None or fitted["dev_balanced_accuracy"] > best["dev_balanced_accuracy"] + 1e-12:
            best = {**fitted, "weights": list(weights)}
    return {**best, "n_weight_candidates": len(weight_candidates(kind))}


def matched_threshold(answerable_scores, target):
    scores = np.asarray(answerable_scores)
    k = int(np.argmin(np.abs(np.arange(1, len(scores) + 1) / len(scores) - target))) + 1
    return float(np.sort(scores)[-k]), k


def matched_bootstrap(an_scores, ie_scores, target, idx_an, idx_ie):
    """Paired stratified bootstrap. Weights fixed; thresholds re-found in each replicate.

    Arrays are (variant, item). Ties are all accepted; achieved coverage is returned,
    never silently broken using IE labels or arbitrary item IDs.
    """
    an, ie = np.asarray(an_scores), np.asarray(ie_scores)
    values = []
    for a, i in zip(an, ie):
        tau, k = matched_threshold(a, target)
        sampled_a, sampled_i = a[idx_an], i[idx_ie]
        taus = np.partition(-sampled_a, k - 1, axis=1)[:, k - 1] * -1
        re_uar = (sampled_i >= taus[:, None]).mean(axis=1)
        fixed_uar = (sampled_i >= tau).mean(axis=1)
        values.append({"tau": tau, "k": k, "point_uar": float(np.mean(i >= tau)),
                       "point_coverage": float(np.mean(a >= tau)),
                       "rethreshold_uar": re_uar, "fixed_uar": fixed_uar,
                       "rethreshold_coverage": (sampled_a >= taus[:, None]).mean(axis=1),
                       "fixed_coverage": (sampled_a >= tau).mean(axis=1),
                       "rethreshold_taus": taus})
    return values


def compute_vector_features(question, texts, query_vector, chunk_vectors, conflict_cues, alpha):
    """Actual feature arithmetic from stored query/chunk vectors; no replayed scores."""
    from .text_utils import term_coverage
    similarities = chunk_vectors @ query_vector
    pairwise = chunk_vectors @ chunk_vectors.T
    coverage = term_coverage(question, " ".join(texts))[0]
    consistency = float(pairwise[np.triu_indices(len(texts), 1)].mean())
    sentences = [s for t in texts for s in re.split(r"(?<=[.؟!?؛])\s+", t) if s.strip()]
    cue_count = sum(any(re.search(rf"(^|\s){re.escape(c)}(\s|$|[،:؛])", s.lower())
                        for c in conflict_cues) for s in sentences)
    relevance = float(np.max(similarities))
    return {"relevance": relevance, "term_coverage": coverage, "consistency": consistency,
            "coverage": alpha * relevance + (1 - alpha) * coverage,
            "conflict": cue_count / max(len(sentences), 1)}
