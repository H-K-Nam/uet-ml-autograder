# Implementation Plan: Minimal Web Interface & Grading API

**Feature**: `003-web-interface`  
**Milestone**: Tuần 5  
**Spec Reference**: [spec.md](file:///d:/uet-ml-autograder/specs/003-web-interface/spec.md)  

---

## 1. Technical Context
- **Backend**: FastAPI + Uvicorn (`python-multipart` cho file upload)
- **Frontend**: Streamlit
- **Testing**: `pytest` + `fastapi.testclient.TestClient` (`httpx`)

## 2. Component Design
1. `src/service/grader_service.py`: Chứa `grade_submission(submission_path, assignment_dir, local=False, timeout=30)` và `list_assignments(assignments_root)`.
2. `src/cli.py`: Gọi `grade_submission` từ `src/service/grader_service.py`.
3. `src/web/api.py`: Khởi tạo ứng dụng FastAPI với các endpoint `/health`, `/assignments`, `/grade`.
4. `src/web/app.py`: Giao diện Streamlit cho phép chọn bài tập, upload file, chọn chế độ chạy và hiển thị kết quả.
