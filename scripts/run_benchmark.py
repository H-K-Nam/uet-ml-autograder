"""Automated benchmark runner for UET ML Autograder empirical evaluation."""
import json
import statistics
import tempfile
from pathlib import Path
from typing import Any, Dict, List
import click

from src.sandbox import DockerSandbox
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


def run_security_probes(local: bool) -> List[Dict[str, Any]]:
    """Run adversarial robustness and sandbox isolation probes."""
    probes: List[Dict[str, Any]] = []
    a1_dir = ASSIGNMENTS_DIR / "01_linear_regression"

    with tempfile.TemporaryDirectory(prefix="uet_sec_probe_") as tmp:
        tmp_path = Path(tmp)

        # 1. Compilation Error probe
        ce_file = tmp_path / "syntax_err.py"
        ce_file.write_text("def compute_mse(:\n    pass\n", encoding="utf-8")
        r_ce = grade_submission(ce_file, a1_dir, local=local, timeout=5)
        probes.append({
            "probe": "Syntax Error Rejection",
            "expected": "COMPILATION_ERROR",
            "actual": r_ce["status"],
            "passed": r_ce["status"] == "COMPILATION_ERROR",
        })

        # 2. Runtime Error probe
        re_file = tmp_path / "runtime_err.py"
        re_file.write_text("x = 1 / 0\n", encoding="utf-8")
        r_re = grade_submission(re_file, a1_dir, local=local, timeout=5)
        probes.append({
            "probe": "Runtime Crash Containment",
            "expected": "RUNTIME_ERROR",
            "actual": r_re["status"],
            "passed": r_re["status"] == "RUNTIME_ERROR",
        })

        # 3. Docker-only Network & Read-Only FS probes
        if not local:
            net_dir = tmp_path / "net_probe"
            net_dir.mkdir()
            (net_dir / "runner.py").write_text(
                "import urllib.request\n"
                "try:\n"
                "    urllib.request.urlopen('https://www.google.com', timeout=3)\n"
                "    print('ACCESSIBLE')\n"
                "except Exception as e:\n"
                "    print('BLOCKED:', type(e).__name__)\n",
                encoding="utf-8",
            )
            net_res = DockerSandbox(timeout_seconds=10).run_grading(net_dir)
            probes.append({
                "probe": "Docker Network Isolation (network_mode=none)",
                "expected": "BLOCKED",
                "actual": net_res.stdout.strip(),
                "passed": "BLOCKED" in net_res.stdout,
            })

            ro_dir = tmp_path / "ro_probe"
            ro_dir.mkdir()
            (ro_dir / "runner.py").write_text(
                "try:\n"
                "    open('/sandbox/hacked.txt', 'w').write('x')\n"
                "    print('WRITABLE')\n"
                "except OSError as e:\n"
                "    print('BLOCKED:', type(e).__name__)\n",
                encoding="utf-8",
            )
            ro_res = DockerSandbox(timeout_seconds=10).run_grading(ro_dir)
            probes.append({
                "probe": "Docker Read-Only Mount (/sandbox ro)",
                "expected": "BLOCKED",
                "actual": ro_res.stdout.strip(),
                "passed": "BLOCKED" in ro_res.stdout,
            })

    return probes


def format_markdown_summary(
    results: List[Dict[str, Any]],
    probes: List[Dict[str, Any]],
) -> str:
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

    lines.extend([
        "",
        "## Security & Robustness Probes",
        "",
        "| Probe | Expected | Actual | Result |",
        "| :--- | :--- | :--- | :---: |",
    ])
    for p in probes:
        badge = "PASS" if p["passed"] else "FAIL"
        lines.append(f"| {p['probe']} | `{p['expected']}` | `{p['actual']}` | **{badge}** |")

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
    probes = run_security_probes(local=local)
    output_dir.mkdir(parents=True, exist_ok=True)

    json_path = output_dir / "results.json"
    md_path = output_dir / "summary.md"

    payload = {"benchmarks": results, "security_probes": probes}
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    md_path.write_text(format_markdown_summary(results, probes), encoding="utf-8")

    click.echo(f"Benchmark completed ({len(results)} cases, {runs} runs each, {len(probes)} probes).")
    click.echo(f"Saved: {json_path} and {md_path}")


if __name__ == "__main__":
    main()
