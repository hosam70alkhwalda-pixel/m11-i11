"""Orchestrator -- runs the three eval harnesses, reads /metrics, writes report.

Usage:
    python eval_runner.py --output reports/evaluation-report.md
"""

import argparse
import os
import sys

import eval_ner
import eval_kg
import eval_rag
from lib import metrics_reader


def _fmt(value, digits=4):
    """Format a value for the report; falls back to '-' for missing data."""
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, (int, float)):
        return f"{value:.{digits}f}"
    return "-" if value is None else str(value)


def assemble_report(ner_result, kg_result, rag_result, metrics_signals) -> str:
    """Return the Markdown report body.

    Required sections (autograder checks):
      - ## Headline -- three parseable numbers (NER F1, KG EM, RAG grounding rate).
      - ## Methodologies -- the three methodology paragraphs (copy from
        eval_ner.py, eval_kg.py, eval_rag.py docstrings).
      - ## Per-Endpoint Detail -- per-question table + sample failures per
        endpoint.
      - ## Derived /metrics Signals -- p95 latency, error rate, total request
        count for each of /extract, /kg/query, /rag/answer.

    Per-item rows are read defensively via `.get()` -- orchestration can be
    exercised with sentinel per-item dicts that don't carry every field a
    live harness run would produce, and a missing field must never crash
    report assembly.
    """
    ner_precision, ner_recall, ner_f1, ner_per_doc = ner_result
    kg_em, kg_per_question = kg_result
    rag_grounding, rag_per_question = rag_result

    def row(*cells):
        return "| " + " | ".join(str(c) for c in cells) + " |"

    lines = ["# M11 Integration -- Evaluation Report", ""]

    # ---- Headline -----------------------------------------------------
    rag_declined = sum(1 for r in rag_per_question if r.get("status") == "declined")
    rag_denominator = len(rag_per_question) - rag_declined
    rag_display = f"{rag_grounding:.4f}" if rag_denominator > 0 else "0.0 (all declined)"

    lines += [
    "## Headline",
    "",
    f"- **NER Precision:** {ner_precision:.4f}",
    f"- **NER Recall:** {ner_recall:.4f}",
    f"- **NER F1:** {ner_f1:.4f} (floor: >= 0.65)",
    f"- **NL -> Cypher Exact-Match:** {kg_em:.4f} (floor: >= 0.80)",
    f"- **RAG Grounding Rate:** {rag_display} (floor: >= 0.85)",
    "",
]

# ---- Per-Endpoint Detail -------------------------------------------
    lines += ["## Per-Endpoint Detail", ""]

    # NER detail
    lines += ["### NER Extraction (`/extract`)", ""]
    lines.append(row("document_id", "TP", "FP", "FN", "Precision", "Recall", "F1"))
    lines.append(row(*["---"] * 7))
    for r in ner_per_doc:
        lines.append(
            row(
                r.get("document_id", r.get("doc_id", "-")),
                _fmt(r.get("tp")),
                _fmt(r.get("fp")),
                _fmt(r.get("fn")),
                _fmt(r.get("precision")),
                _fmt(r.get("recall")),
                _fmt(r.get("f1")),
            )
        )
    lines.append("")
    lines.append("**Sample failures**")
    lines.append("")
    ner_failures = [r for r in ner_per_doc if r.get("fp", 0) > 0 or r.get("fn", 0) > 0][:5]
    if not ner_failures:
        lines.append("_No failures observed on this run._")
    for r in ner_failures:
        lines.append(f"- **{r.get('document_id', r.get('doc_id', '-'))}**")
        lines.append(f"  - Gold: `{r.get('gold_entities')}`")
        lines.append(f"  - Predicted: `{r.get('predicted_entities')}`")
    lines.append("")

    # KG detail
    lines += ["### KG (/kg/query)", ""]
    lines.append(row("question_id", "status", "gold_cypher",
                     "predicted_cypher", "passed"))
    lines.append(row(*["---"] * 5))
    for r in kg_per_question:
        lines.append(
            row(
                r.get("question_id", "-"),
                r.get("status", "-"),
                f"`{r.get('gold_cypher')}`",
                f"`{r.get('predicted_cypher')}`",
                r.get("passed", r.get("match", "-")),
            )
        )
    lines.append("")
    lines.append("**Sample failures**")
    lines.append("")
    kg_failures = [r for r in kg_per_question if r.get("status") == "error" or r.get("passed") is False][:5]
    if not kg_failures:
        lines.append("_No failures observed on this run._")
    for r in kg_failures:
        lines.append(f"- **{r.get('question_id', '-')}** ({r.get('status', '-')})")
        lines.append(f"  - Gold: `{r.get('gold_cypher')}`")
        lines.append(f"  - Predicted: `{r.get('predicted_cypher')}`")
    lines.append("")

    # RAG detail
    lines += ["### RAG (/rag/answer)", ""]
    lines.append(row("question_id", "status", "grounded", "citations"))
    lines.append(row(*["---"] * 4))
    for r in rag_per_question:
        lines.append(row(r.get("question_id", "-"), r.get("status", "-"), r.get("grounded", "-"), r.get("citations")))
    lines.append("")
    lines.append("**Sample failures**")
    lines.append("")
    rag_failures = [r for r in rag_per_question if r.get("status") == "answered" and r.get("grounded") is False][:5]
    if not rag_failures:
        lines.append("_No failures observed on this run._")
    for r in rag_failures:
        lines.append(f"- **{r.get('question_id', '-')}**")
        lines.append(f"  - Answer: `{r.get('answer')}`")
        lines.append(f"  - Citations: `{r.get('citations')}`")
        lines.append(f"  - Candidates: `{r.get('candidate_ids')}`")
    lines.append("")

    # ---- Derived /metrics Signals ---------------------------------------
    lines += ["## Derived /metrics Signals", ""]
    lines.append(row("Endpoint", "p95 Latency (s)", "Error Rate", "Request Count"))
    lines.append(row(*["---"] * 4))
    for path in ("/extract", "/kg/query", "/rag/answer"):
        signals = metrics_signals.get(path, {})
        lines.append(
            row(
                f"`{path}`",
                _fmt(signals.get("p95_latency")),
                _fmt(signals.get("error_rate")),
                _fmt(signals.get("request_count"), digits=0),
            )
        )
    lines.append("")

    return "\n".join(lines)



    # ---- Methodologies (verbatim from the harness docstrings) ---------
    lines += [
        "## Methodologies",
        "",
        "### NER F1",
        "",
        eval_ner.__doc__.strip(),
        "",
        "### NL -> Cypher Exact-Match",
        "",
        eval_kg.__doc__.strip(),
        "",
        "### RAG Grounding Rate",
        "",
        eval_rag.__doc__.strip(),
        "",
    ]

    


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        default="reports/evaluation-report.md",
        help="Where to write the Markdown report.",
    )
    args = parser.parse_args(argv)

    print("Running NER harness (/extract)...")
    ner_result = eval_ner.run()
    print(f"  NER F1 = {ner_result[2]:.4f}")

    print("Running NL->Cypher harness (/kg/query)...")
    kg_result = eval_kg.run()
    print(f"  NL->Cypher EM = {kg_result[0]:.4f}")

    print("Running RAG harness (/rag/answer)...")
    rag_result = eval_rag.run()
    print(f"  RAG grounding rate = {rag_result[0]:.4f}")

    print("Reading /metrics signals...")
    # Scrape /metrics once and reuse the body for all three getters instead
    # of hitting /metrics three separate times.
    metrics_body = metrics_reader.scrape_metrics()
    metrics_signals = {}
    for path in ("/extract", "/kg/query", "/rag/answer"):
        metrics_signals[path] = {
            "p95_latency": metrics_reader.get_p95_latency(path, body=metrics_body),
            "error_rate": metrics_reader.get_error_rate(path, body=metrics_body),
            "request_count": metrics_reader.get_request_count(path, body=metrics_body),
        }

    report = assemble_report(ner_result, kg_result, rag_result, metrics_signals)

    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    with open(args.output, "w", encoding="utf-8") as fh:
        fh.write(report)

    print(f"Report written to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
