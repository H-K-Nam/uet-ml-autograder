"""Automated benchmark runner for UET ML Autograder empirical evaluation."""
import json
import statistics
from pathlib import Path
from typing import Any, Dict, List
import click

from src.service import grade_submission

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSIGNMENTS_DIR = PROJECT_ROOT / "assignments"

BENCHMARK_CASES = [
    ("01_linear_regression", "sample_solution_correct.py", 15),
    ("01_linear_regression", "sample_solution_correct.ipynb", 15),
    ("01_linear_regression", "sample_solution_wrong.py", 15),
    ("01_linear_regression", "sample_solution_timeout.py", 3),
    ("02_knn_decision_tree", "sample_correct.py", 15),
    ("02_knn_decision_tree", "sample_correct.ipynb", 15),
    ("02_knn_decision_tree", "sample_low_f1.py", 15),
    ("03_sklearn_pipeline", "sample_correct.py", 15),
    ("03_sklearn_pipeline", "sample_correct.ipynb", 15),
    ("03_sklearn_pipeline", "sample_no_preprocessing.py", 15),
]


def run_all_benchmarks(runs: int, local: bool) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    for assignment_id, filename, timeout in BENCHMARK_CASES:
        assignment_dir = ASSIGNMENTS_DIR / assignment_id
        submission_path = assignment_dir / filename
        times: List[float] = []
        mems: List[float] = []
        last_report: Dict[str, Any] = {}

        for _ in range(runs):
            report = grade_submission(
                submission_path=submission_path,
                assignment_dir=assignment_dir,
                local=local,
                timeout=timeout,
            )
            times.append(report["execution_time_seconds"])
            if report.get("peak_memory_mb") is not None:
                mems.append(report["peak_memory_mb"])
            last_report = report

        results.append(
            {
                "assignment": assignment_id,
                "submission": filename,
                "mode": "local" if local else "docker",
                "runs": runs,
                "status": last_report["status"],
                "score": last_report["score"],
                "max_score": last_report["max_score"],
                "mean_time_s": round(statistics.mean(times), 3),
                "std_time_s": round(statistics.stdev(times), 3) if len(times) > 1 else 0.0,
                "min_time_s": round(min(times), 3),
                "max_time_s": round(max(times), 3),
                "peak_memory_mb": round(max(mems), 3) if mems else None,
            }
        )
    return results


def format_markdown_summary(results: List[Dict[str, Any]]) -> str:
    lines = [
        "# Benchmark Results Summary",
        "",
        "| Assignment | Submission | Mode | Status | Score | Mean Time (s) | Peak RAM (MB) |",
        "| :--- | :--- | :--- | :--- | :---: | :---: | :---: |",
    ]
    for r in results:
        mem_str = f"{r['peak_memory_mb']}" if r.get("peak_memory_mb") is not None else "N/A"
        lines.append(
            f"| `{r['assignment']}` | `{r['submission']}` | {r['mode']} | "
            f"`{r['status']}` | {r['score']:g}/{r['max_score']:g} | "
            f"{r['mean_time_s']} ± {r['std_time_s']} | {mem_str} |"
        )
    return "\n".join(lines) + "\n"


@click.command()
@click.option("--runs", default=3, type=int, help="Number of repetitions per test case.")
@click.option("--local", is_flag=True, default=False, help="Run in local subprocess mode.")
@click.option(
    "--output-dir",
    default="benchmarks",
    type=click.Path(path_type=Path),
    help="Directory to write benchmark results.",
)
def main(runs: int, local: bool, output_dir: Path):
    """Run empirical benchmarks across all sample assignments."""
    results = run_all_benchmarks(runs=runs, local=local)
    output_dir.mkdir(parents=True, exist_ok=True)

    json_path = output_dir / "results.json"
    md_path = output_dir / "summary.md"

    json_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(format_markdown_summary(results), encoding="utf-8")

    click.echo(f"Benchmark completed ({len(results)} cases, {runs} runs each).")
    click.echo(f"Saved: {json_path} and {md_path}")


if __name__ == "__main__":
    main()
