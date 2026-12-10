"""Shared grading service orchestrating extraction, sandbox execution, and reporting."""
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import yaml

from src.evaluator import generate_runner_code
from src.extractor import extract_code_from_notebook
from src.sandbox import DockerSandbox


def _parse_score(stdout: str) -> Tuple[Optional[float], Optional[float]]:
    """Extract score and max_score from 'Final Score: X/Y' in test output."""
    match = re.search(
        r"Final Score:\s*([0-9]+(?:\.[0-9]+)?)\s*/\s*([0-9]+(?:\.[0-9]+)?)",
        stdout,
    )
    if match:
        return float(match.group(1)), float(match.group(2))
    return None, None


def _extract_peak_memory(stdout: str) -> Tuple[Optional[float], str]:
    """Extract internal peak memory marker from stdout and return cleaned stdout."""
    peak_mb: Optional[float] = None
    cleaned_lines: List[str] = []
    for line in stdout.splitlines():
        if line.startswith("__UET_PEAK_MEM_MB__:"):
            try:
                peak_mb = float(line.split(":", 1)[1].strip())
            except ValueError:
                pass
        else:
            cleaned_lines.append(line)
    return peak_mb, "\n".join(cleaned_lines)


def list_assignments(assignments_root: Path) -> List[Dict[str, str]]:
    """Discover valid assignments containing tests/test_suite.py."""
    if not assignments_root.exists():
        return []

    results: List[Dict[str, str]] = []
    for item in sorted(assignments_root.iterdir()):
        if not item.is_dir():
            continue
        if not (item / "tests" / "test_suite.py").exists():
            continue

        problem_file = item / "problem.md"
        problem_md = problem_file.read_text(encoding="utf-8") if problem_file.exists() else ""
        first_line = problem_md.splitlines()[0].lstrip("# ").strip() if problem_md else item.name
        results.append(
            {
                "id": item.name,
                "title": first_line,
                "problem_md": problem_md,
            }
        )
    return results


def load_assignment_config(assignment_dir: Path) -> Dict[str, Any]:
    """Load per-assignment config.yaml with safe defaults."""
    defaults: Dict[str, Any] = {
        "timeout_seconds": 30,
        "mem_limit": "512m",
        "random_seed": 42,
        "max_score": 100.0,
    }
    config_path = assignment_dir / "config.yaml"
    if not config_path.exists():
        return defaults
    loaded = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    return {**defaults, **loaded}


def grade_submission(
    submission_path: Path,
    assignment_dir: Path,
    local: bool = False,
    timeout: Optional[int] = None,
    python_executable: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Grade a student submission (.py or .ipynb) against an assignment test suite.

    Returns a structured dictionary with status, score, execution_time_seconds, stdout, and stderr.
    """
    if submission_path.suffix == ".ipynb":
        student_code = extract_code_from_notebook(submission_path)
    elif submission_path.suffix == ".py":
        student_code = submission_path.read_text(encoding="utf-8")
    else:
        raise ValueError(f"Unsupported file extension: {submission_path.suffix}")

    test_file = assignment_dir / "tests" / "test_suite.py"
    if not test_file.exists():
        raise FileNotFoundError(f"Missing test file: {test_file}")
    test_code = test_file.read_text(encoding="utf-8")

    config = load_assignment_config(assignment_dir)
    effective_timeout = timeout if timeout is not None else int(config.get("timeout_seconds", 30))
    mem_limit = str(config.get("mem_limit", "512m"))
    random_seed = int(config.get("random_seed", 42))
    default_max_score = float(config.get("max_score", 100.0))

    # Pre-flight syntax check (Compilation Error detection)
    try:
        compile(student_code, submission_path.name, "exec")
    except SyntaxError as exc:
        return {
            "submission": submission_path.name,
            "assignment": assignment_dir.name,
            "mode": "local" if local else "docker",
            "status": "COMPILATION_ERROR",
            "score": 0.0,
            "max_score": default_max_score,
            "execution_time_seconds": 0.0,
            "peak_memory_mb": 0.0,
            "exit_code": 1,
            "stdout": "",
            "stderr": f"{type(exc).__name__}: {exc.msg} (line {exc.lineno})",
        }

    runner_code = generate_runner_code(student_code, test_code, random_seed=random_seed)

    temp_dir = Path(tempfile.mkdtemp(prefix="uet_grader_"))
    try:
        runner_path = temp_dir / "runner.py"
        runner_path.write_text(runner_code, encoding="utf-8")

        data_dir = assignment_dir / "data"
        if data_dir.exists():
            shutil.copytree(data_dir, temp_dir / "data")

        is_timeout = False
        oom = False
        start_time = time.perf_counter()

        if local:
            py_exec = python_executable or sys.executable
            try:
                proc = subprocess.run(
                    [py_exec, str(runner_path)],
                    cwd=str(temp_dir),
                    capture_output=True,
                    text=True,
                    timeout=effective_timeout,
                )
                stdout = proc.stdout
                stderr = proc.stderr
                exit_code = proc.returncode
            except subprocess.TimeoutExpired as e:
                stdout = (e.stdout or "") if hasattr(e, "stdout") else ""
                stderr = f"Process timed out after {effective_timeout} seconds."
                exit_code = -1
                is_timeout = True
        else:
            sandbox = DockerSandbox(mem_limit=mem_limit, timeout_seconds=effective_timeout)
            result = sandbox.run_grading(temp_dir, runner_script="runner.py")
            stdout = result.stdout
            stderr = result.stderr
            exit_code = result.exit_code
            is_timeout = result.timeout
            oom = result.oom_killed

        elapsed = round(time.perf_counter() - start_time, 3)
        peak_memory_mb, cleaned_stdout = _extract_peak_memory(stdout)

        score, max_score = _parse_score(cleaned_stdout)
        if is_timeout:
            status = "TIME_LIMIT_EXCEEDED"
        elif oom:
            status = "MEMORY_LIMIT_EXCEEDED"
        elif exit_code == 0:
            status = "PASSED"
        elif score is not None:
            status = "WRONG_ANSWER"
        else:
            status = "RUNTIME_ERROR"

        return {
            "submission": submission_path.name,
            "assignment": assignment_dir.name,
            "mode": "local" if local else "docker",
            "status": status,
            "score": score if score is not None else (default_max_score if exit_code == 0 else 0.0),
            "max_score": max_score if max_score is not None else default_max_score,
            "execution_time_seconds": elapsed,
            "peak_memory_mb": peak_memory_mb,
            "exit_code": exit_code,
            "stdout": cleaned_stdout.strip(),
            "stderr": stderr.strip(),
        }
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
