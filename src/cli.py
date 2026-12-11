"""Command Line Interface for UET ML Autograder."""
import json
import sys
from pathlib import Path
from typing import Optional
import click

from src.service import grade_submission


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
    default=None,
    type=int,
    help="Execution timeout in seconds (overrides assignment config.yaml).",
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
    timeout: Optional[int],
    output_format: str,
    output: Optional[Path],
):
    """Grade a Machine Learning submission against assignment test suite."""
    is_json = output_format.lower() == "json"

    if not is_json:
        click.echo(f"=== Grading Submission: {submission.name} ===")
        click.echo(f"Assignment Directory: {assignment}")
        click.echo("Running in local mode (subprocess)..." if local else "Running in Docker sandbox...")

    try:
        report = grade_submission(
            submission_path=submission,
            assignment_dir=assignment,
            local=local,
            timeout=timeout,
        )
    except (ValueError, FileNotFoundError) as exc:
        click.echo(str(exc), err=True)
        sys.exit(1)

    if output is not None:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    if is_json:
        click.echo(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        click.echo("\n--- Execution Output ---")
        if report["stdout"]:
            click.echo(report["stdout"])
        if report["stderr"]:
            click.echo(f"Errors/Logs:\n{report['stderr']}", err=True)

        click.echo("\n--- Final Verdict ---")
        click.echo(f"Execution Time: {report['execution_time_seconds']}s")
        status = report["status"]
        if status == "TIME_LIMIT_EXCEEDED":
            click.echo("Verdict: TIME LIMIT EXCEEDED (Timeout)")
        elif status == "MEMORY_LIMIT_EXCEEDED":
            click.echo("Verdict: MEMORY LIMIT EXCEEDED (OOM)")
        elif status == "COMPILATION_ERROR":
            click.echo("Verdict: COMPILATION ERROR (Syntax Error)")
        elif status == "RUNTIME_ERROR":
            click.echo("Verdict: RUNTIME ERROR")
        elif status == "WRONG_ANSWER":
            click.echo(f"Verdict: WRONG ANSWER ({report['score']:g}/{report['max_score']:g})")
        elif status == "PASSED":
            click.echo(f"Verdict: ALL TESTS PASSED ({report['score']:g}/{report['max_score']:g})")
        else:
            click.echo(f"Verdict: FAILED (Exit Code {report['exit_code']})")

    sys.exit(0 if report["status"] == "PASSED" else 1)


if __name__ == "__main__":
    main()
