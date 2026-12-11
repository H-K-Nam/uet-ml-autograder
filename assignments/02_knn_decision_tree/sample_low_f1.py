"""Sample low-performing submission for Assignment 2 (always predicts class 0)."""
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
    return np.zeros(len(X_test), dtype=int)


def predict_decision_tree(X_train, y_train, X_test, max_depth=3):
    return np.zeros(len(X_test), dtype=int)
