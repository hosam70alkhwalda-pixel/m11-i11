"""RAG grounding-rate evaluation harness for the M11 Integration.

Methodology (RAG grounding rate -- citation-resolves-to-retrieved-chunk):

Filter to the question_ids in the gold fixture (`data/rag_questions.json`).
For each question: (i) call POST /rag/answer; (ii) read the candidate set
from the response's `retrieved` field (each entry carries a `chunk_id`).
A response is grounded iff (a) `response.citations` has length >= 1, AND
(b) every `chunk_id` in `response.citations` is in the candidate set for
the same question. Decline-exclusion: if
`response.answer` is exactly the canonical decline string (case-sensitive,
punctuation-sensitive, exact match against "I cannot answer this from the
available sources."), the question is excluded from the denominator (counted
as "declined", not "ungrounded"). Aggregate as grounding rate = grounded /
(total - declined). Threshold floor: grounding rate >= 0.85. Edge case: if
every question declines, the denominator is 0; the report writes `0.0 (all
declined)` rather than dividing by zero.

This methodology paragraph appears verbatim in the integration spec, the
learner Integration Task page, and this docstring -- per the Evaluation
Methodology Rule.
"""

import json
import os
from typing import Tuple

import httpx

from lib.grounding_scorer import is_decline, is_grounded


API_URL = os.environ.get("API_URL", "http://localhost:8000")
FIXTURE_PATH = os.path.join(os.path.dirname(__file__), "data", "rag_questions.json")


def load_fixture():
    """Return the gold fixture as a list of {question_id, question, k, ...}."""
    with open(FIXTURE_PATH) as fh:
        return json.load(fh)


def run() -> Tuple[float, list]:
    """Run the harness end-to-end. Returns (grounding_rate, per_question_results)."""
    fixture = load_fixture()

    per_question_results = []
    grounded_count = 0
    declined_count = 0

    # Default httpx timeout (5s) is too short for /rag/answer on a cold
    # cache -- use a generous 60s timeout per the common-pitfalls note.
    for item in fixture:
        question_id = item["question_id"]
        question = item["question"]
        k = item["k"]

        response = httpx.post(f"{API_URL}/rag/answer", json={"question": question, "k": k}, timeout=60.0)
        response.raise_for_status()
        body = response.json()

        if is_decline(body):
            declined_count += 1
            per_question_results.append(
                {
                    "question_id": question_id,
                    "question": question,
                    "answer": body.get("answer"),
                    "citations": body.get("citations", []),
                    "candidate_ids": None,
                    "status": "declined",
                    "grounded": None,
                }
            )
            continue

        # Candidate set comes from the *same* call's retrieved field, so it
        # is guaranteed to reflect the same k used to generate the answer --
        # avoids the "re-run with a different k" pitfall.
        candidate_ids = [c["chunk_id"] for c in body.get("retrieved", [])]
        grounded = is_grounded(body, candidate_ids)

        if grounded:
            grounded_count += 1

        per_question_results.append(
            {
                "question_id": question_id,
                "question": question,
                "answer": body.get("answer"),
                "citations": body.get("citations", []),
                "candidate_ids": candidate_ids,
                "status": "answered",
                "grounded": grounded,
            }
        )

    denominator = len(fixture) - declined_count
    grounding_rate = grounded_count / denominator if denominator > 0 else 0.0
    return grounding_rate, per_question_results


if __name__ == "__main__":
    rate, results = run()
    print(f"RAG grounding rate={rate:.4f}")
