"""Check manuscript/live-run separation from saved artifacts; no model requests.

    python -m src.check_live_alignment [--pdf-text path]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / "results/live_e2e_2026-12-11_v1/summary.json"
DEFAULT_TEX = ROOT / "paper/evidence-aware-persian-rag/evidence-aware-persian-rag-revised.tex"


def plain_tex(text):
    text = re.sub(r"\\(?:textbf|emph)\{([^{}]*)\}", r"\1", text)
    text = re.sub(r"\\(?:,|%)", " ", text)
    return text.replace("~", " ").strip()


def abstract_text(tex):
    return plain_tex(re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S).group(1))


def manuscript_sections(tex):
    def section(start, end):
        return tex.split(start, 1)[1].split(end, 1)[0]
    return {
        "Introduction H4/Contributions": section("We evaluate ", r"\section{Related Work}"),
        "IV-C": section(r"\subsection{Models and Settings}", r"\subsection{Metrics}"),
        "IV-F": section(r"\subsection{Protocol and Sampling Variance}", r"\section{Results and Discussion}"),
        "V-E": section(r"\subsection{Latency and Memory}", r"\subsection{Limitations}"),
        "Table I": re.search(r"\\begin\{table\*\}(.*?)\\end\{table\*\}", tex, re.S).group(1),
        "Conclusion": section(r"\section{Conclusion}", r"\bibliographystyle"),
    }


def audit(pdf_text=None, tex_path=None):
    tex_file = tex_path or DEFAULT_TEX
    if not tex_file.is_absolute():
        tex_file = ROOT / tex_file
    if not tex_file.exists():
        raise SystemExit(f"FAIL  manuscript not found: {tex_file}")
    tex = tex_file.read_text(encoding="utf-8")
    print(f"Manuscript: {tex_file.relative_to(ROOT) if tex_file.is_relative_to(ROOT) else tex_file}")
    print(f"Manuscript sha256: {hashlib.sha256(tex_file.read_bytes()).hexdigest()}")
    summary = json.loads(LIVE.read_text(encoding="utf-8"))
    protocol = json.loads((LIVE.parent / "protocol.json").read_text(encoding="utf-8"))
    checks = []

    def check(label, condition):
        checks.append(bool(condition))
        print(f"{'PASS' if condition else 'FAIL'}  {label}")

    abstract = abstract_text(tex)
    count = len(abstract.split())
    print(f"Abstract source whitespace words: {count}")
    check("Abstract <= 240 words", count <= 240)
    for phrase in ("0.996, 0.896 and 0.178", "1.000, 0.959 and 0.689", "0.51",
                   "0.956", "0.222", "0.178", "0.398", "0.44", "2076"):
        check(f"Abstract retains {phrase}", phrase in abstract)
    check("live latency 0.398 rounds summary mean", f"{summary['generation']['per_query_total_s']['mean']:.3f}" == "0.398")
    check("live sampled GPU delta 2076 agrees with summary", summary["memory"]["gpu_delta_mb"] == 2076)
    check("live GPU delta equals sampled peak minus baseline", summary["memory"]["gpu_peak_mb"] - summary["memory"]["gpu_baseline_mb"] == summary["memory"]["gpu_delta_mb"])
    check("gate agreement and TEST size agree with summary", summary["decisions"]["agreement_refit_vs_archived"] == summary["decisions"]["n_test"] == 180)
    check("F16 qualifier is the embedding, generator stays Q4_K_M",
          protocol["models"]["embedding"]["details"]["quantization_level"] == "F16"
          and protocol["models"]["generator"]["details"]["quantization_level"] == "Q4_K_M")
    for label, text in manuscript_sections(tex).items():
        check(f"{label} distinguishes live 0.398 from historical 0.44", "0.398" in text and "0.44" in text)
    check("no blanket H4 untested claim", not re.search(r"H4.{0,100}(?:untested|could not be tested)", tex, re.S | re.I))
    check("memory caveat includes Ollama CPU processes", "client RSS omits Ollama's CPU processes" in tex)
    vb = tex.split(r"\subsection{Main Results}", 1)[1].split(r"\subsection{UAR--Coverage Operating Curve}", 1)[0]
    body = vb.split(r"\end{table*}", 1)[1]
    footnote = vb.split(r"\parbox{\textwidth}", 1)[1].split(r"\end{table*}", 1)[0]
    check("rounding coincidence is only in Table I footnote", "rounding coincidence" in footnote and "rounding coincidence" not in body and tex.count("rounding coincidence") == 1)
    check("Table V labels historical VRAM separately", "VRAM above, hist." in tex)
    check("Table V has separate measured live rows",
          ("Live-stage sum (s/query)" in tex or "Live C latency (s/query)" in tex)
          and "Live system GPU delta (MiB)" in tex)
    if pdf_text:
        text = pdf_text.read_text(encoding="utf-8")
        pdf_abstract = text.split("Abstract—", 1)[1].split("Index Terms—", 1)[0]
        words = len(pdf_abstract.split())
        print(f"Abstract pdftotext whitespace words: {words}")
        check("PDF Abstract <= 240 words", words <= 240)
        check("PDF includes distinct live/historical latencies", "0.398" in text and "0.44" in text)
        check("PDF has exactly one rounding-coincidence sentence", text.count("rounding coincidence") == 1)
        check("PDF forbidden draft strings absent", not re.search(r"Fig\. 2|Fig\. 3|old draft|settles it|misjudgment|is not supported", text))
    print(f"\n{sum(checks)}/{len(checks)} live-alignment checks pass")
    return all(checks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf-text", type=Path)
    parser.add_argument("--tex", type=Path, default=DEFAULT_TEX,
                        help="LaTeX manuscript to check (default: revised release-bundle manuscript)")
    args = parser.parse_args()
    raise SystemExit(0 if audit(args.pdf_text, args.tex) else 1)


if __name__ == "__main__":
    main()
