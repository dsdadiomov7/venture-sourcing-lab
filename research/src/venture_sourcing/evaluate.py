"""Metrics for classification and ordered opportunity retrieval."""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score, precision_score, recall_score


RELEVANCE_GAIN = {"low": 0, "medium": 1, "high": 2}


def classification_metrics(y_true: Sequence[str], y_pred: Sequence[str]) -> dict[str, Any]:
    labels = ["low", "medium", "high"]
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "macro_precision": precision_score(y_true, y_pred, labels=labels, average="macro", zero_division=0),
        "macro_recall": recall_score(y_true, y_pred, labels=labels, average="macro", zero_division=0),
        "macro_f1": f1_score(y_true, y_pred, labels=labels, average="macro", zero_division=0),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=labels).tolist(),
        "per_class": classification_report(y_true, y_pred, labels=labels, output_dict=True, zero_division=0),
    }


def precision_at_k(labels_in_rank_order: Sequence[str], k: int = 10, relevant: set[str] | None = None) -> float:
    relevant = relevant or {"high"}
    top = list(labels_in_rank_order[:k])
    if not top:
        return 0.0
    return sum(label in relevant for label in top) / len(top)


def recall_at_k(labels_in_rank_order: Sequence[str], k: int = 10, relevant: set[str] | None = None) -> float:
    relevant = relevant or {"high"}
    total_relevant = sum(label in relevant for label in labels_in_rank_order)
    if total_relevant == 0:
        return 0.0
    return sum(label in relevant for label in labels_in_rank_order[:k]) / total_relevant


def ndcg_at_k(labels_in_rank_order: Sequence[str], k: int = 10) -> float:
    gains = [RELEVANCE_GAIN.get(label, 0) for label in labels_in_rank_order]
    dcg = sum((2**gain - 1) / math.log2(index + 2) for index, gain in enumerate(gains[:k]))
    ideal = sorted(gains, reverse=True)
    idcg = sum((2**gain - 1) / math.log2(index + 2) for index, gain in enumerate(ideal[:k]))
    return dcg / idcg if idcg else 0.0
