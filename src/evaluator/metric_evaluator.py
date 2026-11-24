"""Metric evaluation and threshold-based scoring utilities for ML assignments."""
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
)


@dataclass(frozen=True)
class ThresholdRule:
    """Defines a single scoring tier based on a metric threshold."""

    threshold: float
    points: float
    label: str = ""


def compute_classification_metrics(
    y_true: Sequence[Any],
    y_pred: Sequence[Any],
    average: str = "macro",
) -> Dict[str, float]:
    """Compute standard classification metrics (accuracy, precision, recall, f1)."""
    y_t = np.asarray(y_true)
    y_p = np.asarray(y_pred)

    return {
        "accuracy": float(accuracy_score(y_t, y_p)),
        "precision": float(precision_score(y_t, y_p, average=average, zero_division=0)),
        "recall": float(recall_score(y_t, y_p, average=average, zero_division=0)),
        "f1": float(f1_score(y_t, y_p, average=average, zero_division=0)),
    }


def compute_regression_metrics(
    y_true: Sequence[float],
    y_pred: Sequence[float],
) -> Dict[str, float]:
    """Compute standard regression metrics (mse, mae, r2)."""
    y_t = np.asarray(y_true, dtype=float)
    y_p = np.asarray(y_pred, dtype=float)

    return {
        "mse": float(mean_squared_error(y_t, y_p)),
        "mae": float(mean_absolute_error(y_t, y_p)),
        "r2": float(r2_score(y_t, y_p)),
    }


def score_by_thresholds(
    value: float,
    rules: Sequence[ThresholdRule],
    higher_is_better: bool = True,
) -> Tuple[float, str]:
    """
    Evaluate a metric value against ordered threshold rules for partial credit.

    Returns (points, label) for the highest-scoring matching rule, or (0.0, "BELOW_THRESHOLD").
    """
    if not rules:
        return 0.0, "NO_RULES"

    sorted_rules = sorted(
        rules,
        key=lambda r: r.threshold,
        reverse=higher_is_better,
    )

    for rule in sorted_rules:
        if higher_is_better and value >= rule.threshold:
            return float(rule.points), rule.label or f">= {rule.threshold}"
        if not higher_is_better and value <= rule.threshold:
            return float(rule.points), rule.label or f"<= {rule.threshold}"

    return 0.0, "BELOW_THRESHOLD"


def format_confusion_matrix(
    y_true: Sequence[Any],
    y_pred: Sequence[Any],
    labels: Optional[List[Any]] = None,
) -> str:
    """Format a readable text confusion matrix for terminal/report output."""
    y_t = np.asarray(y_true)
    y_p = np.asarray(y_pred)

    if labels is None:
        labels = sorted(np.unique(np.concatenate([y_t, y_p])).tolist())

    cm = confusion_matrix(y_t, y_p, labels=labels)
    str_labels = [str(lbl) for lbl in labels]
    col_width = max([len(s) for s in str_labels] + [5]) + 2

    header = "True\\Pred".ljust(col_width) + "".join(s.rjust(col_width) for s in str_labels)
    separator = "-" * len(header)
    rows = [header, separator]

    for lbl, row in zip(str_labels, cm):
        row_str = lbl.ljust(col_width) + "".join(str(int(val)).rjust(col_width) for val in row)
        rows.append(row_str)

    return "\n".join(rows)
