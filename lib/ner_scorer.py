"""NER scoring functions -- testable in isolation.

Per the integration spec methodology paragraph (NER F1): exact-match on
(entity_text, entity_label), micro-averaged across documents.

The split between this module and eval_ner.py exists so the scoring logic is
unit-testable without a live backend (see tests/test_learner_methodology.py
and the autograder's test_ner_scorer_micro_f1).
"""
from typing import Dict, List, Sequence, Tuple


def score_document(predictions: Sequence[dict], gold: Sequence[dict]) -> Tuple[int, int, int]:
    """Return (tp, fp, fn) for one document.

    A prediction matches a gold entity iff entity_text AND entity_label are
    equal (string equality on both fields). Each gold entity matches at most
    one prediction; each prediction matches at most one gold entity.
    """
    # One-to-one matching: as each prediction is scored it consumes at most
    # one gold entity, so duplicate predictions/gold entries are each scored
    # independently instead of collapsing into a single match.
    remaining_gold: List[dict] = list(gold)
    tp = 0
    fp = 0

    for pred in predictions:
        pred_text = pred.get("entity_text")
        pred_label = pred.get("entity_label")

        match_index = None
        for i, gold_entity in enumerate(remaining_gold):
            if (
                gold_entity.get("entity_text") == pred_text
                and gold_entity.get("entity_label") == pred_label
            ):
                match_index = i
                break

        if match_index is not None:
            tp += 1
            del remaining_gold[match_index]
        else:
            fp += 1

    fn = len(remaining_gold)
    return tp, fp, fn


def compute_micro_f1(
    predictions_by_doc: Dict[str, List[dict]],
    gold_by_doc: Dict[str, List[dict]],
) -> Tuple[float, float, float]:
    """Return (precision, recall, f1) micro-averaged across documents.

    Sum TP / FP / FN over all documents in the gold set, then compute.
    Edge cases per the methodology:
      - If TP + FP == 0, precision is 0.0.
      - If TP + FN == 0, recall is 0.0.
      - If both numerators are 0, F1 is 0.0 (not NaN).
    """
    total_tp = 0
    total_fp = 0
    total_fn = 0

    # Iterate over the gold document set -- documents with no predictions
    # still contribute their gold entities as false negatives.
    for doc_id, gold_entities in gold_by_doc.items():
        predicted_entities = predictions_by_doc.get(doc_id, [])
        tp, fp, fn = score_document(predicted_entities, gold_entities)
        total_tp += tp
        total_fp += fp
        total_fn += fn

    precision = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
    recall = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0.0

    if precision + recall == 0:
        f1 = 0.0
    else:
        f1 = 2 * precision * recall / (precision + recall)

    return precision, recall, f1
