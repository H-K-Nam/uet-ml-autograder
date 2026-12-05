"""Test suite for Assignment 3: Scikit-learn Classification Pipeline."""
import sys
import numpy as np
from sklearn.metrics import accuracy_score, f1_score
from sklearn.pipeline import Pipeline


def _score_by_thresholds(value: float, rules):
    for threshold, points, label in sorted(rules, key=lambda r: r[0], reverse=True):
        if value >= threshold:
            return points, label
    return 0, "BELOW_THRESHOLD"


def run_tests():
    total_score = 0
    max_score = 100

    print("Running Test Suite for Scikit-learn Pipeline...")

    train_data = np.loadtxt("data/train.csv", delimiter=",", skiprows=1)
    test_data = np.loadtxt("data/test.csv", delimiter=",", skiprows=1)
    X_train, y_train = train_data[:, :-1], train_data[:, -1].astype(int)
    X_test, y_test = test_data[:, :-1], test_data[:, -1].astype(int)

    pipeline = None
    y_pred = None

    # --- Test 1: Valid sklearn Pipeline (30 points) ---
    try:
        pipeline, y_pred = build_and_predict(X_train, y_train, X_test)
        assert isinstance(pipeline, Pipeline), "First return value must be an sklearn Pipeline."
        assert len(pipeline.steps) >= 2, "Pipeline must contain at least preprocessing and classifier steps."
        total_score += 30
        print("[PASS] Test 1: Valid sklearn Pipeline (+30/30)")
    except Exception as e:
        print(f"[FAIL] Test 1: Pipeline validation failed: {e}")

    # --- Test 2: Metric Evaluation on test set with NaNs (70 points) ---
    try:
        if y_pred is None:
            raise ValueError("No predictions returned from build_and_predict.")
        y_pred_arr = np.asarray(y_pred, dtype=int)
        assert y_pred_arr.shape == y_test.shape, f"Expected shape {y_test.shape}, got {y_pred_arr.shape}"

        acc = float(accuracy_score(y_test, y_pred_arr))
        f1 = float(f1_score(y_test, y_pred_arr, average="macro", zero_division=0))

        rules = [
            (0.85, 70, "EXCELLENT"),
            (0.75, 50, "GOOD"),
            (0.65, 30, "PASS"),
        ]
        pts, tier = _score_by_thresholds(f1, rules)
        total_score += pts
        print(f"Metrics -> Accuracy: {acc:.4f}, Macro F1: {f1:.4f} (Tier: {tier})")
        if pts > 0:
            print(f"[PASS] Test 2: Pipeline Evaluation (+{pts}/70)")
        else:
            print(f"[FAIL] Test 2: Macro F1 {f1:.4f} below minimum threshold 0.65 (+0/70)")
    except Exception as e:
        print(f"[FAIL] Test 2: Pipeline Evaluation failed: {e}")

    print(f"\nFinal Score: {total_score}/{max_score}")
    if total_score < max_score:
        sys.exit(1)


if __name__ == "__main__":
    run_tests()
