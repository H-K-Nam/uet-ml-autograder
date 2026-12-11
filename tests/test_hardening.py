"""QA hardening tests for error classification, OOM inspection, config.yaml, and peak memory."""
from pathlib import Path
from unittest.mock import MagicMock, patch
import pytest

from src.sandbox.docker_manager import DockerSandbox, ExecutionResult
from src.service import grade_submission, load_assignment_config

ASSIGNMENTS_DIR = Path(__file__).resolve().parents[1] / "assignments"


def test_compilation_error_classification(tmp_path: Path):
    sub = tmp_path / "bad_syntax.py"
    sub.write_text("def compute_mse(:\n    pass\n", encoding="utf-8")

    report = grade_submission(sub, ASSIGNMENTS_DIR / "01_linear_regression", local=True)
    assert report["status"] == "COMPILATION_ERROR"
    assert report["score"] == 0.0
    assert "SyntaxError" in report["stderr"]


def test_runtime_error_classification(tmp_path: Path):
    sub = tmp_path / "runtime_err.py"
    sub.write_text("x = 1 / 0\n", encoding="utf-8")

    report = grade_submission(sub, ASSIGNMENTS_DIR / "01_linear_regression", local=True)
    assert report["status"] == "RUNTIME_ERROR"
    assert report["score"] == 0.0
    assert "ZeroDivisionError" in report["stderr"]


def test_wrong_answer_classification():
    sub = ASSIGNMENTS_DIR / "01_linear_regression" / "sample_solution_wrong.py"
    report = grade_submission(sub, ASSIGNMENTS_DIR / "01_linear_regression", local=True)
    assert report["status"] == "WRONG_ANSWER"
    assert report["score"] == 0.0
    assert report["peak_memory_mb"] is not None


def test_timeout_classification():
    sub = ASSIGNMENTS_DIR / "01_linear_regression" / "sample_solution_timeout.py"
    report = grade_submission(sub, ASSIGNMENTS_DIR / "01_linear_regression", local=True, timeout=2)
    assert report["status"] == "TIME_LIMIT_EXCEEDED"


def test_mle_classification_via_sandbox_mock(tmp_path: Path):
    sub = tmp_path / "oom_sub.py"
    sub.write_text("x = [1] * 10\n", encoding="utf-8")

    mock_result = ExecutionResult(
        exit_code=137,
        stdout="",
        stderr="Killed",
        timeout=False,
        oom_killed=True,
    )
    with patch("src.service.grader_service.DockerSandbox.run_grading", return_value=mock_result):
        report = grade_submission(sub, ASSIGNMENTS_DIR / "01_linear_regression", local=False)
    assert report["status"] == "MEMORY_LIMIT_EXCEEDED"


def test_docker_sandbox_reloads_container_for_oom(tmp_path: Path):
    mock_container = MagicMock()
    mock_container.wait.return_value = {"StatusCode": 137}
    mock_container.attrs = {"State": {"OOMKilled": False}}

    def reload_side_effect():
        mock_container.attrs = {"State": {"OOMKilled": True}}

    mock_container.reload.side_effect = reload_side_effect
    mock_container.logs.return_value = b""

    mock_client = MagicMock()
    mock_client.containers.create.return_value = mock_container

    sandbox = DockerSandbox()
    sandbox._client = mock_client

    res = sandbox.run_grading(tmp_path)
    mock_container.reload.assert_called_once()
    assert res.oom_killed is True


def test_load_assignment_config(tmp_path: Path):
    cfg = load_assignment_config(ASSIGNMENTS_DIR / "01_linear_regression")
    assert cfg["timeout_seconds"] == 15
    assert cfg["mem_limit"] == "512m"
    assert cfg["random_seed"] == 42

    # Fallback when config.yaml does not exist
    fallback = load_assignment_config(tmp_path)
    assert fallback["timeout_seconds"] == 30
    assert fallback["mem_limit"] == "512m"
