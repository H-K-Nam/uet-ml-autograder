"""Test suite for Assignment 2: KNN Classification & Metric Evaluation."""
import sys
import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score


def _score_by_thresholds(value: float, rules):
    for threshold, points, label in sorted(rules, key=lambda r: r[0], reverse=True):
        if value >= threshold:
            return points, label
    return 0, "BELOW_THRESHOLD"


def _format_cm(y_true, y_pred):
    labels = sorted(np.unique(np.concatenate([y_true, y_pred])).tolist())
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    header = "True\\Pred  " + "  ".join(f"{lbl:>4}" for lbl in labels)
    lines = [header, "-" * len(header)]
    for lbl, row in zip(labels, cm):
        lines.append(f"{lbl:<9}  " + "  ".join(f"{int(v):>4}" for v in row))
    return "\n".join(lines)


def run_tests():
    total_score = 0
    max_score = 100

    print("Running Test Suite for KNN Classification...")

    # --- Test 1: euclidean_distance (30 points) ---
    try:
        v1 = np.array([1.0, 2.0, 3.0])
        v2 = np.array([4.0, 6.0, 3.0])
        expected_dist = 5.0
        actual_dist = euclidean_distance(v1, v2)
        assert np.isclose(actual_dist, expected_dist, atol=1e-5), (
            f"Expected distance {expected_dist}, got {actual_dist}"
        )
        total_score += 30
        print("[PASS] Test 1: euclidean_distance (+30/30)")
    except Exception as e:
        print(f"[FAIL] Test 1: euclidean_distance failed: {e}")

    # --- Test 2: predict_knn metric evaluation on hidden test set (70 points) ---
    try:
        train_data = np.loadtxt("data/train.csv", delimiter=",", skiprows=1)
        test_data = np.loadtxt("data/test.csv", delimiter=",", skiprows=1)

        X_train, y_train = train_data[:, :-1], train_data[:, -1].astype(int)
        X_test, y_test = test_data[:, :-1], test_data[:, -1].astype(int)

        y_pred = np.asarray(predict_knn(X_train, y_train, X_test, k=5), dtype=int)
        assert y_pred.shape == y_test.shape, (
            f"Expected shape {y_test.shape}, got {y_pred.shape}"
        )

        acc = float(accuracy_score(y_test, y_pred))
        f1 = float(f1_score(y_test, y_pred, average="macro", zero_division=0))

        rules = [
            (0.80, 70, "EXCELLENT"),
            (0.70, 50, "GOOD"),
            (0.60, 30, "PASS"),
        ]
        pts, tier = _score_by_thresholds(f1, rules)
        total_score += pts

        print(f"Metrics -> Accuracy: {acc:.4f}, Macro F1: {f1:.4f} (Tier: {tier})")
        print("Confusion Matrix:")
        print(_format_cm(y_test, y_pred))

        if pts > 0:
            print(f"[PASS] Test 2: predict_knn (+{pts}/70)")
        else:
            print(f"[FAIL] Test 2: Macro F1 {f1:.4f} is below minimum threshold 0.60 (+0/70)")
    except Exception as e:
        print(f"[FAIL] Test 2: predict_knn failed: {e}")

    print(f"\nFinal Score: {total_score}/{max_score}")
    if total_score < max_score:
        sys.exit(1)


if __name__ == "__main__":
    run_tests()
