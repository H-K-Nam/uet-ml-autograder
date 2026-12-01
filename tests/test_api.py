"""Integration tests for FastAPI grading endpoints."""
from pathlib import Path
from fastapi.testclient import TestClient

from src.web.api import app

client = TestClient(app)
ASSIGNMENTS_DIR = Path(__file__).resolve().parents[1] / "assignments"


def test_health_endpoint():
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert isinstance(data["docker_available"], bool)


def test_list_assignments():
    resp = client.get("/assignments")
    assert resp.status_code == 200
    ids = [a["id"] for a in resp.json()["assignments"]]
    assert "01_linear_regression" in ids
    assert "02_knn_decision_tree" in ids


def test_grade_py_submission_local():
    sample_file = ASSIGNMENTS_DIR / "01_linear_regression" / "sample_solution_correct.py"
    with sample_file.open("rb") as f:
        resp = client.post(
            "/grade",
            data={"assignment_id": "01_linear_regression", "mode": "local", "timeout": "15"},
            files={"file": ("sample_solution_correct.py", f, "text/x-python")},
        )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "PASSED"
    assert body["score"] == 100.0


def test_grade_ipynb_submission_local():
    sample_file = ASSIGNMENTS_DIR / "02_knn_decision_tree" / "sample_correct.ipynb"
    with sample_file.open("rb") as f:
        resp = client.post(
            "/grade",
            data={"assignment_id": "02_knn_decision_tree", "mode": "local", "timeout": "15"},
            files={"file": ("sample_correct.ipynb", f, "application/json")},
        )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "PASSED"
    assert body["score"] == 100.0


def test_grade_invalid_extension():
    resp = client.post(
        "/grade",
        data={"assignment_id": "01_linear_regression", "mode": "local"},
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert resp.status_code == 400


def test_grade_unknown_assignment():
    resp = client.post(
        "/grade",
        data={"assignment_id": "99_nonexistent", "mode": "local"},
        files={"file": ("sol.py", b"print(1)", "text/x-python")},
    )
    assert resp.status_code == 404
