"""YOUR tests for the evaluation methodology helpers.

Per the integration guide, write at least 3 substantive tests against the
scorer helpers in `lib/`. At least 1 assertion per test. The autograder
enforces the structure via AST.
"""

from lib import cypher_normalizer
from lib import grounding_scorer
from lib import ner_scorer


def test_ner_scorer_handles_perfect_match():
    """ner_scorer.compute_micro_f1 returns (1.0, 1.0, 1.0) on identical predictions and gold."""
    gold_by_doc = {
        "doc1": [{"entity_text": "Amman", "entity_label": "LOC"}],
        "doc2": [{"entity_text": "Ahmmed", "entity_label": "PER"}],
        "doc3": [{"entity_text": "AI.SPIRE", "entity_label": "ORG"}],
    }
    predictions_by_doc = {
        "doc1": [{"entity_text": "Amman", "entity_label": "LOC"}],
        "doc2": [{"entity_text": "Ahmmed", "entity_label": "PER"}],
        "doc3": [{"entity_text": "AI.SPIRE", "entity_label": "ORG"}],
    }

    precision, recall, f1 = ner_scorer.compute_micro_f1(predictions_by_doc, gold_by_doc)

    assert precision == 1.0
    assert recall == 1.0
    assert f1 == 1.0


def test_ner_scorer_handles_disjoint_predictions():
    """ner_scorer.compute_micro_f1 returns F1 ~= 0.0 when predictions are disjoint from gold."""
    gold_by_doc = {
        "doc1": [{"entity_text": "Amman", "entity_label": "LOC"}],
        "doc2": [{"entity_text": "Ahmmed", "entity_label": "PER"}],
        "doc3": [{"entity_text": "AI.SPIRE", "entity_label": "ORG"}],
    }
    predictions_by_doc = {
        "doc1": [{"entity_text": "Berlin", "entity_label": "LOC"}],
        "doc2": [{"entity_text": "Levi", "entity_label": "PER"}],
        "doc3": [{"entity_text": "Google", "entity_label": "ORG"}],
    }

    precision, recall, f1 = ner_scorer.compute_micro_f1(predictions_by_doc, gold_by_doc)

    assert precision == 0.0
    assert recall == 0.0
    assert f1 == 0.0


def test_cypher_normalizer_collapses_whitespace_and_uppercases_keywords():
    """cypher_normalizer.normalize_cypher collapses whitespace runs and uppercases keywords."""
    raw = "match   (n:Recipe)\n where  n.name = 'Kunafa'\nreturn n order   by  n.name  limit 5"

    normalized = cypher_normalizer.normalize_cypher(raw)

    # Whitespace collapse: no run of 2+ spaces survives.
    assert "  " not in normalized
    assert not normalized.startswith(" ")
    assert not normalized.endswith(" ")

    # Keyword uppercasing, including the two-word "ORDER BY" keyword.
    assert normalized.startswith("MATCH")
    assert "WHERE" in normalized
    assert "RETURN" in normalized
    assert "ORDER BY" in normalized
    assert "LIMIT" in normalized

    # Idempotency: normalizing an already-normalized string is a no-op.
    assert cypher_normalizer.normalize_cypher(normalized) == normalized


def test_grounding_scorer_excludes_declines():
    """grounding_scorer.is_decline returns True for the canonical decline string only."""
    assert grounding_scorer.is_decline({"answer": "I cannot answer this from the available sources."}) is True
    assert grounding_scorer.is_decline({"answer": "Hello"}) is False
    # Missing trailing period must NOT match -- exact-match, not prefix-match.
    assert grounding_scorer.is_decline({"answer": "I cannot answer this from the available sources"}) is False


def test_grounding_scorer_denominator_excludes_declined_items():
    """Given 10 answered + 5 declined items, the effective denominator is 10."""
    responses = [{"answer": "This is a grounded answer."} for _ in range(10)]
    responses += [{"answer": "I cannot answer this from the available sources."} for _ in range(5)]

    declined_count = sum(1 for r in responses if grounding_scorer.is_decline(r))
    denominator = len(responses) - declined_count

    assert declined_count == 5
    assert denominator == 10


def test_grounding_scorer_membership_requires_every_citation_resolved():
    """grounding_scorer.is_grounded requires every cited chunk_id to be in the candidate set."""
    candidates = {"chunk-1", "chunk-2", "chunk-3"}

    fully_grounded = {
        "answer": "ok",
        "citations": [{"chunk_id": "chunk-1"}, {"chunk_id": "chunk-2"}],
    }
    partially_ungrounded = {
        "answer": "ok",
        "citations": [{"chunk_id": "chunk-1"}, {"chunk_id": "chunk-99"}],
    }
    no_citations = {"answer": "ok", "citations": []}

    assert grounding_scorer.is_grounded(fully_grounded, candidates) is True
    assert grounding_scorer.is_grounded(partially_ungrounded, candidates) is False
    assert grounding_scorer.is_grounded(no_citations, candidates) is False
