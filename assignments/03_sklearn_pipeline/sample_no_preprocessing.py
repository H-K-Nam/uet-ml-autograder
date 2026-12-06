"""Sample failing submission missing SimpleImputer for NaN values."""
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def build_and_predict(X_train, y_train, X_test):
    # Fails on datasets containing NaN because SimpleImputer is omitted
    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression()),
    ])
    pipe.fit(X_train, y_train)
    return pipe, pipe.predict(X_test)
