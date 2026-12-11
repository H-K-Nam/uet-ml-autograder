"""Test suite for Assignment 2: KNN & Decision Tree Classification."""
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

    print("Running Test Suite for KNN & Decision Tree Classification...")

    # --- Test 1: euclidean_distance (20 points) ---
    try:
        v1 = np.array([1.0, 2.0, 3.0])
        v2 = np.array([4.0, 6.0, 3.0])
        actual_dist = euclidean_distance(v1, v2)
        assert np.isclose(actual_dist, 5.0, atol=1e-5), f"Expected 5.0, got {actual_dist}"
        total_score += 20
        print("[PASS] Test 1: euclidean_distance (+20/20)")
    except Exception as e:
        print(f"[FAIL] Test 1: euclidean_distance failed: {e}")

    # --- Test 2: gini_impurity (20 points) ---
    try:
        g_half = gini_impurity(np.array([0, 0, 1, 1]))
        g_pure = gini_impurity(np.array([2, 2, 2]))
        assert np.isclose(g_half, 0.5, atol=1e-5), f"Expected 0.5, got {g_half}"
        assert np.isclose(g_pure, 0.0, atol=1e-5), f"Expected 0.0, got {g_pure}"
        total_score += 20
        print("[PASS] Test 2: gini_impurity (+20/20)")
    except Exception as e:
        print(f"[FAIL] Test 2: gini_impurity failed: {e}")

    train_data = np.loadtxt("data/train.csv", delimiter=",", skiprows=1)
    test_data = np.loadtxt("data/test.csv", delimiter=",", skiprows=1)
    X_train, y_train = train_data[:, :-1], train_data[:, -1].astype(int)
    X_test, y_test = test_data[:, :-1], test_data[:, -1].astype(int)

    # --- Test 3: predict_knn metric evaluation (30 points) ---
    try:
        y_pred_knn = np.asarray(predict_knn(X_train, y_train, X_test, k=5), dtype=int)
        assert y_pred_knn.shape == y_test.shape, f"Shape mismatch: {y_pred_knn.shape}"
        acc_knn = float(accuracy_score(y_test, y_pred_knn))
        f1_knn = float(f1_score(y_test, y_pred_knn, average="macro", zero_division=0))
        pts_knn, tier_knn = _score_by_thresholds(
            f1_knn, [(0.80, 30, "EXCELLENT"), (0.70, 20, "GOOD"), (0.60, 10, "PASS")]
        )
        total_score += pts_knn
        print(f"KNN Metrics -> Accuracy: {acc_knn:.4f}, Macro F1: {f1_knn:.4f} (Tier: {tier_knn})")
        print("KNN Confusion Matrix:")
        print(_format_cm(y_test, y_pred_knn))
        if pts_knn > 0:
            print(f"[PASS] Test 3: predict_knn (+{pts_knn}/30)")
        else:
            print(f"[FAIL] Test 3: KNN Macro F1 {f1_knn:.4f} below 0.60 (+0/30)")
    except Exception as e:
        print(f"[FAIL] Test 3: predict_knn failed: {e}")

    # --- Test 4: predict_decision_tree metric evaluation (30 points) ---
    try:
        y_pred_dt = np.asarray(
            predict_decision_tree(X_train, y_train, X_test, max_depth=4), dtype=int
        )
        assert y_pred_dt.shape == y_test.shape, f"Shape mismatch: {y_pred_dt.shape}"
        acc_dt = float(accuracy_score(y_test, y_pred_dt))
        f1_dt = float(f1_score(y_test, y_pred_dt, average="macro", zero_division=0))
        pts_dt, tier_dt = _score_by_thresholds(
            f1_dt, [(0.75, 30, "EXCELLENT"), (0.65, 20, "GOOD"), (0.55, 10, "PASS")]
        )
        total_score += pts_dt
        print(f"Decision Tree Metrics -> Accuracy: {acc_dt:.4f}, Macro F1: {f1_dt:.4f} (Tier: {tier_dt})")
        if pts_dt > 0:
            print(f"[PASS] Test 4: predict_decision_tree (+{pts_dt}/30)")
        else:
            print(f"[FAIL] Test 4: Decision Tree Macro F1 {f1_dt:.4f} below 0.55 (+0/30)")
    except Exception as e:
        print(f"[FAIL] Test 4: predict_decision_tree failed: {e}")

    print(f"\nFinal Score: {total_score}/{max_score}")
    if total_score < max_score:
        sys.exit(1)


if __name__ == "__main__":
    run_tests()
