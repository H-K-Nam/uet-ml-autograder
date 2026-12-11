"""FastAPI backend for UET ML Autograder."""
import shutil
import tempfile
from pathlib import Path
from typing import Optional
import docker
from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from src.service import grade_submission, list_assignments

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ASSIGNMENTS_DIR = PROJECT_ROOT / "assignments"

app = FastAPI(
    title="UET ML Autograder API",
    description="Automated Machine Learning assignment grading service.",
    version="0.3.0",
)


def _is_docker_available() -> bool:
    try:
        client = docker.from_env()
        client.ping()
        return True
    except Exception:
        return False


@app.get("/health")
def health_check():
    """Return service and Docker daemon health status."""
    return {
        "status": "ok",
        "docker_available": _is_docker_available(),
    }


@app.get("/assignments")
def get_assignments():
    """List available assignments and their problem descriptions."""
    return {"assignments": list_assignments(ASSIGNMENTS_DIR)}


@app.post("/grade")
async def grade_endpoint(
    file: UploadFile = File(...),
    assignment_id: str = Form(...),
    mode: str = Form("docker"),
    timeout: Optional[int] = Form(None),
):
    """Upload a .py or .ipynb submission and grade it against the selected assignment."""
    filename = file.filename or "submission.py"
    suffix = Path(filename).suffix.lower()
    if suffix not in {".py", ".ipynb"}:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file extension '{suffix}'. Only .py and .ipynb are allowed.",
        )

    assignment_dir = ASSIGNMENTS_DIR / assignment_id
    if not assignment_dir.exists() or not (assignment_dir / "tests" / "test_suite.py").exists():
        raise HTTPException(
            status_code=404,
            detail=f"Assignment '{assignment_id}' not found.",
        )

    if mode not in {"docker", "local"}:
        raise HTTPException(
            status_code=400,
            detail="Invalid mode. Must be 'docker' or 'local'.",
        )

    temp_dir = Path(tempfile.mkdtemp(prefix="uet_api_upload_"))
    try:
        saved_path = temp_dir / Path(filename).name
        content = await file.read()
        saved_path.write_bytes(content)

        report = grade_submission(
            submission_path=saved_path,
            assignment_dir=assignment_dir,
            local=(mode == "local"),
            timeout=timeout,
        )
        return report
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
