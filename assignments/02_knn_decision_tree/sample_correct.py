"""Sample correct submission for Assignment 2: KNN & Decision Tree."""
import numpy as np


def euclidean_distance(x1, x2):
    return float(np.sqrt(np.sum((x1 - x2) ** 2)))


def gini_impurity(y):
    if len(y) == 0:
        return 0.0
    _, counts = np.unique(y, return_counts=True)
    probs = counts / len(y)
    return float(1.0 - np.sum(probs ** 2))


def predict_knn(X_train, y_train, X_test, k=5):
    preds = []
    for x in X_test:
        distances = [euclidean_distance(x, x_tr) for x_tr in X_train]
        k_indices = np.argsort(distances)[:k]
        k_labels = y_train[k_indices]
        values, counts = np.unique(k_labels, return_counts=True)
        preds.append(int(values[np.argmax(counts)]))
    return np.array(preds)


def _majority_class(y):
    values, counts = np.unique(y, return_counts=True)
    return int(values[np.argmax(counts)])


def _build_tree(X, y, depth, max_depth):
    if depth >= max_depth or len(np.unique(y)) == 1 or len(y) < 2:
        return {"leaf": True, "label": _majority_class(y)}

    best_gain = -1.0
    best_feat, best_thresh = None, None
    parent_gini = gini_impurity(y)
    n_samples, n_features = X.shape

    for feat in range(n_features):
        thresholds = np.unique(X[:, feat])
        for thresh in thresholds:
            left_mask = X[:, feat] <= thresh
            right_mask = ~left_mask
            if not np.any(left_mask) or not np.any(right_mask):
                continue
            w_left = np.sum(left_mask) / n_samples
            w_right = 1.0 - w_left
            gain = parent_gini - (w_left * gini_impurity(y[left_mask]) + w_right * gini_impurity(y[right_mask]))
            if gain > best_gain:
                best_gain = gain
                best_feat = feat
                best_thresh = float(thresh)

    if best_feat is None or best_gain <= 1e-7:
        return {"leaf": True, "label": _majority_class(y)}

    left_mask = X[:, best_feat] <= best_thresh
    return {
        "leaf": False,
        "feature": best_feat,
        "threshold": best_thresh,
        "left": _build_tree(X[left_mask], y[left_mask], depth + 1, max_depth),
        "right": _build_tree(X[~left_mask], y[~left_mask], depth + 1, max_depth),
    }


def _predict_one(node, x):
    if node["leaf"]:
        return node["label"]
    if x[node["feature"]] <= node["threshold"]:
        return _predict_one(node["left"], x)
    return _predict_one(node["right"], x)


def predict_decision_tree(X_train, y_train, X_test, max_depth=3):
    tree = _build_tree(X_train, y_train, 0, max_depth)
    return np.array([_predict_one(tree, x) for x in X_test], dtype=int)
