# Feature Specification: Minimal Web Interface & Grading API

**Feature**: `003-web-interface`  
**Milestone**: Tuần 5 (Giao diện web tinh gọn & REST API)  
**Created**: 2026-11-26  
**Status**: Approved  

---

## 1. User Scenarios & Testing

### User Story 1 - Sinh viên nộp bài và xem kết quả qua Web UI (Priority: P1)
Sinh viên truy cập giao diện Streamlit, chọn bài tập (Bài 1 hoặc Bài 2), đọc đề bài `problem.md`, tải lên tệp `.py` hoặc `.ipynb`, và nhấn **Chấm bài** để nhận điểm số, thời gian chạy và log chi tiết.

### User Story 2 - API chấm bài chuẩn REST (Priority: P2)
Backend FastAPI cung cấp các endpoint `/health`, `/assignments`, và `/grade` trả về JSON có cấu trúc chuẩn, sử dụng chung tầng nghiệp vụ với CLI.

---

## 2. Functional Requirements
- **FR-001**: Tách logic chấm bài dùng chung vào `src/service/grader_service.py` để cả CLI và FastAPI gọi cùng một luồng xử lý.
- **FR-002**: `GET /health` trả về trạng thái dịch vụ và Docker Engine.
- **FR-003**: `GET /assignments` tự động liệt kê các bài tập trong thư mục `assignments/`.
- **FR-004**: `POST /grade` nhận file `.py`/`.ipynb`, `assignment_id`, `mode` (`docker`|`local`), `timeout`, trả về JSON report.
- **FR-005**: Giao diện Streamlit (`src/web/app.py`) hiển thị trực quan đề bài, bảng điểm, trạng thái (`PASSED`/`FAILED`/`TIME_LIMIT_EXCEEDED`/`MEMORY_LIMIT_EXCEEDED`) và log đầu ra.
