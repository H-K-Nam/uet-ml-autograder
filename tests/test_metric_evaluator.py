"""Unit tests for metric evaluator and threshold scoring."""
import numpy as np

from src.evaluator.metric_evaluator import (
    ThresholdRule,
    compute_classification_metrics,
    compute_regression_metrics,
    format_confusion_matrix,
    score_by_thresholds,
)


def test_compute_classification_metrics():
    y_true = [0, 1, 2, 0, 1, 2]
    y_pred = [0, 1, 2, 0, 2, 2]

    metrics = compute_classification_metrics(y_true, y_pred)
    assert np.isclose(metrics["accuracy"], 5 / 6, atol=1e-6)
    assert 0.0 <= metrics["precision"] <= 1.0
    assert 0.0 <= metrics["recall"] <= 1.0
    assert 0.0 <= metrics["f1"] <= 1.0


def test_compute_regression_metrics():
    y_true = [1.0, 2.0, 3.0, 4.0]
    y_pred = [1.0, 2.5, 2.5, 5.0]

    metrics = compute_regression_metrics(y_true, y_pred)
    assert np.isclose(metrics["mse"], 0.375, atol=1e-6)
    assert np.isclose(metrics["mae"], 0.5, atol=1e-6)
    assert metrics["r2"] > 0.5


def test_score_by_thresholds_higher_is_better():
    rules = [
        ThresholdRule(threshold=0.85, points=70, label="EXCELLENT"),
        ThresholdRule(threshold=0.75, points=50, label="GOOD"),
        ThresholdRule(threshold=0.60, points=30, label="PASS"),
    ]

    assert score_by_thresholds(0.90, rules, higher_is_better=True) == (70.0, "EXCELLENT")
    assert score_by_thresholds(0.80, rules, higher_is_better=True) == (50.0, "GOOD")
    assert score_by_thresholds(0.60, rules, higher_is_better=True) == (30.0, "PASS")
    assert score_by_thresholds(0.45, rules, higher_is_better=True) == (0.0, "BELOW_THRESHOLD")


def test_score_by_thresholds_lower_is_better():
    rules = [
        ThresholdRule(threshold=0.1, points=100, label="EXCELLENT"),
        ThresholdRule(threshold=0.5, points=70, label="ACCEPTABLE"),
    ]

    assert score_by_thresholds(0.05, rules, higher_is_better=False) == (100.0, "EXCELLENT")
    assert score_by_thresholds(0.30, rules, higher_is_better=False) == (70.0, "ACCEPTABLE")
    assert score_by_thresholds(1.20, rules, higher_is_better=False) == (0.0, "BELOW_THRESHOLD")


def test_format_confusion_matrix():
    y_true = [0, 0, 1, 1]
    y_pred = [0, 1, 1, 1]

    table = format_confusion_matrix(y_true, y_pred, labels=[0, 1])
    assert "True\\Pred" in table
    assert "0" in table
    assert "1" in table
