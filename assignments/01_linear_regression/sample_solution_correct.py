import numpy as np


def compute_mse(y_true, y_pred):
    return float(np.mean((np.array(y_true) - np.array(y_pred)) ** 2))


def fit_linear_regression(X, y):
    # Add bias column (ones)
    N = X.shape[0]
    X_b = np.hstack([np.ones((N, 1)), X])
    # Normal equation: w = (X^T X)^-1 X^T y
    w = np.linalg.pinv(X_b.T @ X_b) @ X_b.T @ y
    return w


def gradient_descent(X, y, lr=0.02, epochs=2000):
    N, D = X.shape
    X_b = np.hstack([np.ones((N, 1)), X])
    w = np.zeros(D + 1)
    for _ in range(epochs):
        y_pred = X_b @ w
        grad = (2.0 / N) * (X_b.T @ (y_pred - y))
        w = w - lr * grad
    return w
