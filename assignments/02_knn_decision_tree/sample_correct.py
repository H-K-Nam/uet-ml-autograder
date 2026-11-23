"""Sample correct submission for Assignment 2: KNN Classification."""
import numpy as np


def euclidean_distance(x1, x2):
    return float(np.sqrt(np.sum((x1 - x2) ** 2)))


def predict_knn(X_train, y_train, X_test, k=5):
    preds = []
    for x in X_test:
        distances = [euclidean_distance(x, x_tr) for x_tr in X_train]
        k_indices = np.argsort(distances)[:k]
        k_labels = y_train[k_indices]
        values, counts = np.unique(k_labels, return_counts=True)
        preds.append(int(values[np.argmax(counts)]))
    return np.array(preds)
