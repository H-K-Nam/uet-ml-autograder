# Tasks: Metric-Based Evaluation & Assignment 02

**Feature**: `002-metric-evaluation`  
**Prerequisites**: [spec.md](file:///d:/uet-ml-autograder/specs/002-metric-evaluation/spec.md), [plan.md](file:///d:/uet-ml-autograder/specs/002-metric-evaluation/plan.md)  

---

## Phase 1: Specification & Planning
- [x] **T001**: Tạo đặc tả `spec.md`, thiết kế `plan.md` và danh sách việc `tasks.md` cho Milestone 2.

## Phase 2: Metric Evaluator Engine
- [ ] **T002**: Cài đặt `src/evaluator/metric_evaluator.py` (tính các độ đo phân loại, hồi quy, chấm điểm bậc thang theo ngưỡng và sinh Confusion Matrix).
- [ ] **T003**: Viết bộ unit tests `tests/test_metric_evaluator.py` và chạy `pytest` đạt 100% PASS.

## Phase 3: Structured JSON Reporting in CLI
- [ ] **T004**: Nâng cấp `src/cli.py` bổ sung đo thời gian chạy, trích xuất điểm số, hỗ trợ `--format json` và `--output`.

## Phase 4: Assignment 02 & End-to-End Verification
- [ ] **T005**: Tạo bộ Bài tập 02 `assignments/02_knn_decision_tree/` gồm `problem.md`, dữ liệu `data/train.csv` & `data/test.csv`, và `tests/test_suite.py`.
- [ ] **T006**: Tạo 3 bài nộp mẫu (`sample_correct.py`, `sample_correct.ipynb`, `sample_low_f1.py`) và kiểm chứng E2E qua CLI (cả text và JSON output).
- [ ] **T007**: Hoàn tất kiểm chứng 3 lớp, cập nhật `tasks.md` và hợp nhất vào nhánh `main` với tag `v0.2.0-metrics`.
