"""Streamlit web interface for UET ML Autograder."""
import os
import sys
import tempfile
from pathlib import Path
import requests
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.service import grade_submission, list_assignments

ASSIGNMENTS_DIR = PROJECT_ROOT / "assignments"
API_URL = os.getenv("AUTOGRADER_API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="UET ML Autograder", layout="wide")
st.title("UET ML Autograder")
st.caption("Hệ thống chấm bài tự động môn Học máy — Trường Đại học Công nghệ (VNU-UET)")


def _fetch_assignments():
    try:
        resp = requests.get(f"{API_URL}/assignments", timeout=2)
        if resp.status_code == 200:
            return resp.json().get("assignments", []), True
    except Exception:
        pass
    return list_assignments(ASSIGNMENTS_DIR), False


assignments, api_connected = _fetch_assignments()

with st.sidebar:
    st.header("Cấu hình chấm bài")
    st.info(
        "Chế độ kết nối: FastAPI Backend"
        if api_connected
        else "Chế độ kết nối: Standalone Service"
    )

    if not assignments:
        st.error("Không tìm thấy bài tập nào trong thư mục `assignments/`.")
        st.stop()

    assignment_map = {a["id"]: a for a in assignments}
    selected_id = st.selectbox("Chọn bài tập", options=list(assignment_map.keys()))
    mode = st.radio("Môi trường thực thi", options=["docker", "local"], index=1)
    timeout = st.slider("Giới hạn thời gian (giây)", min_value=5, max_value=60, value=30)

selected_assignment = assignment_map[selected_id]

with st.expander(f"Đề bài: {selected_assignment['title']}", expanded=True):
    st.markdown(selected_assignment["problem_md"] or "_Chưa có mô tả đề bài._")

uploaded_file = st.file_uploader(
    "Tải lên bài làm của bạn (.py hoặc .ipynb)",
    type=["py", "ipynb"],
)

if uploaded_file is not None and st.button("Chấm bài", type="primary"):
    with st.spinner("Đang thực thi kiểm thử..."):
        if api_connected:
            resp = requests.post(
                f"{API_URL}/grade",
                data={
                    "assignment_id": selected_id,
                    "mode": mode,
                    "timeout": str(timeout),
                },
                files={"file": (uploaded_file.name, uploaded_file.getvalue())},
                timeout=timeout + 15,
            )
            if not resp.ok:
                st.error(f"Lỗi API ({resp.status_code}): {resp.text}")
                st.stop()
            report = resp.json()
        else:
            with tempfile.TemporaryDirectory(prefix="uet_ui_") as tmp:
                tmp_path = Path(tmp) / uploaded_file.name
                tmp_path.write_bytes(uploaded_file.getvalue())
                report = grade_submission(
                    submission_path=tmp_path,
                    assignment_dir=ASSIGNMENTS_DIR / selected_id,
                    local=(mode == "local"),
                    timeout=timeout,
                )

    st.divider()
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Trạng thái", report.get("status", "UNKNOWN"))
    col2.metric(
        "Điểm số",
        f"{report.get('score', 0):g} / {report.get('max_score', 100):g}",
    )
    col3.metric("Thời gian chạy", f"{report.get('execution_time_seconds', 0)}s")
    peak_mem = report.get("peak_memory_mb")
    col4.metric("RAM đỉnh (Peak)", f"{peak_mem:.2f} MB" if peak_mem is not None else "N/A")

    if report.get("status") == "PASSED":
        st.success("Chúc mừng! Bài nộp đã vượt qua toàn bộ kiểm thử.")
    else:
        st.error(f"Bài nộp chưa đạt: {report.get('status')}")

    if report.get("stdout"):
        st.subheader("Chi tiết kết quả chấm (Stdout)")
        st.code(report["stdout"], language="text")

    if report.get("stderr"):
        st.subheader("Thông báo lỗi / Logs (Stderr)")
        st.code(report["stderr"], language="text")
