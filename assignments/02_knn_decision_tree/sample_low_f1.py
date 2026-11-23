"""Sample low-performing submission for Assignment 2 (always predicts class 0)."""
import numpy as np


def euclidean_distance(x1, x2):
    return float(np.sqrt(np.sum((x1 - x2) ** 2)))


def predict_knn(X_train, y_train, X_test, k=5):
    # Intentionally poor baseline: always predict class 0
    return np.zeros(len(X_test), dtype=int)
