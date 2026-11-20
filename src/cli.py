"""Command Line Interface for UET ML Autograder."""
import json
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path
from typing import Optional, Tuple
import click

from src.extractor import extract_code_from_notebook
from src.evaluator import generate_runner_code
from src.sandbox import DockerSandbox


def _parse_score(stdout: str) -> Tuple[Optional[float], Optional[float]]:
    """Extract score and max_score from 'Final Score: X/Y' in test output."""
    match = re.search(r"Final Score:\s*([0-9]+(?:\.[0-9]+)?)\s*/\s*([0-9]+(?:\.[0-9]+)?)", stdout)
    if match:
        return float(match.group(1)), float(match.group(2))
    return None, None


@click.command()
@click.option(
    "--submission",
    "-s",
    required=True,
    type=click.Path(exists=True, path_type=Path),
    help="Path to student submission file (.py or .ipynb).",
)
@click.option(
    "--assignment",
    "-a",
    required=True,
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    help="Path to assignment directory containing tests and config.",
)
@click.option(
    "--local",
    is_flag=True,
    default=False,
    help="Run locally in subprocess instead of Docker (fallback mode).",
)
@click.option(
    "--timeout",
    "-t",
    default=30,
    type=int,
    help="Execution timeout in seconds (default 30s).",
)
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["text", "json"], case_sensitive=False),
    default="text",
    help="Output format for grading report (text or json).",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(path_type=Path),
    default=None,
    help="Optional path to write structured JSON report.",
)
def main(
    submission: Path,
    assignment: Path,
    local: bool,
    timeout: int,
    output_format: str,
    output: Optional[Path],
):
    """Grade a Machine Learning submission against assignment test suite."""
    is_json = output_format.lower() == "json"

    if not is_json:
        click.echo(f"=== Grading Submission: {submission.name} ===")
        click.echo(f"Assignment Directory: {assignment}")

    # 1. Extract student code
    if submission.suffix == ".ipynb":
        student_code = extract_code_from_notebook(submission)
    elif submission.suffix == ".py":
        student_code = submission.read_text(encoding="utf-8")
    else:
        click.echo(f"Unsupported file extension: {submission.suffix}", err=True)
        sys.exit(1)

    # 2. Read assignment tests
    test_file = assignment / "tests" / "test_suite.py"
    if not test_file.exists():
        click.echo(f"Missing test file: {test_file}", err=True)
        sys.exit(1)
    test_code = test_file.read_text(encoding="utf-8")

    # 3. Generate combined runner
    runner_code = generate_runner_code(student_code, test_code)

    # 4. Prepare temporary staging directory
    temp_dir = Path(tempfile.mkdtemp(prefix="uet_grader_"))
    try:
        runner_path = temp_dir / "runner.py"
        runner_path.write_text(runner_code, encoding="utf-8")

        # Copy any auxiliary data files from assignment to temp_dir
        data_dir = assignment / "data"
        if data_dir.exists():
            shutil.copytree(data_dir, temp_dir / "data")

        # 5. Execute
        is_timeout = False
        oom = False
        start_time = time.perf_counter()

        if local:
            if not is_json:
                click.echo("Running in local mode (subprocess)...")
            import subprocess
            try:
                proc = subprocess.run(
                    [sys.executable, str(runner_path)],
                    cwd=str(temp_dir),
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                )
                stdout = proc.stdout
                stderr = proc.stderr
                exit_code = proc.returncode
            except subprocess.TimeoutExpired as e:
                stdout = (e.stdout or "") if hasattr(e, "stdout") else ""
                stderr = f"Process timed out after {timeout} seconds."
                exit_code = -1
                is_timeout = True
        else:
            if not is_json:
                click.echo("Running in Docker sandbox...")
            sandbox = DockerSandbox(timeout_seconds=timeout)
            result = sandbox.run_grading(temp_dir, runner_script="runner.py")
            stdout = result.stdout
            stderr = result.stderr
            exit_code = result.exit_code
            is_timeout = result.timeout
            oom = result.oom_killed

        elapsed = round(time.perf_counter() - start_time, 3)

        # 6. Build structured report
        score, max_score = _parse_score(stdout)
        if is_timeout:
            status = "TIME_LIMIT_EXCEEDED"
        elif oom:
            status = "MEMORY_LIMIT_EXCEEDED"
        elif exit_code == 0:
            status = "PASSED"
        else:
            status = "FAILED"

        report = {
            "submission": submission.name,
            "assignment": assignment.name,
            "mode": "local" if local else "docker",
            "status": status,
            "score": score if score is not None else (100.0 if exit_code == 0 else 0.0),
            "max_score": max_score if max_score is not None else 100.0,
            "execution_time_seconds": elapsed,
            "exit_code": exit_code,
            "stdout": stdout.strip(),
            "stderr": stderr.strip(),
        }

        if output is not None:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

        # 7. Output results
        if is_json:
            click.echo(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            click.echo("\n--- Execution Output ---")
            if stdout:
                click.echo(stdout.strip())
            if stderr:
                click.echo(f"Errors/Logs:\n{stderr.strip()}", err=True)

            click.echo("\n--- Final Verdict ---")
            click.echo(f"Execution Time: {elapsed}s")
            if is_timeout:
                click.echo("Verdict: TIME LIMIT EXCEEDED (Timeout)")
            elif oom:
                click.echo("Verdict: MEMORY LIMIT EXCEEDED (OOM)")
            elif exit_code == 0:
                click.echo(f"Verdict: ALL TESTS PASSED ({report['score']:g}/{report['max_score']:g})")
            else:
                click.echo(f"Verdict: FAILED (Exit Code {exit_code})")

        sys.exit(0 if status == "PASSED" else 1)

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
