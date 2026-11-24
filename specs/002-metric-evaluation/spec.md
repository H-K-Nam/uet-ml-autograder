# Feature Specification: Metric-Based Evaluation & Assignment 02

**Feature**: `002-metric-evaluation`  
**Milestone**: Tuần 3-4 (Đánh giá mô hình ML theo độ đo & dung sai)  
**Created**: 2026-12-03  
**Status**: Approved  

---

## 1. User Scenarios & Testing (Kịch bản kiểm thử)

### User Story 1 - Chấm điểm mô hình theo bảng ngưỡng độ đo (Priority: P1)
Giảng viên cấu hình ngưỡng điểm cho bài toán phân loại hoặc hồi quy (ví dụ: Accuracy/F1 $\ge 0.85$ đạt 100% điểm, $0.75 \le \text{F1} < 0.85$ đạt 70% điểm). Hệ thống đánh giá mô hình của sinh viên trên tập dữ liệu kiểm thử ẩn và tính điểm tương ứng.

- **Acceptance Scenarios**:
  1. **Given** dự đoán của mô hình đạt `F1 >= 0.85`, **When** chạy `MetricEvaluator`, **Then** hệ thống trả về tối đa số điểm của bài toán và trạng thái `PASS`.
  2. **Given** dự đoán đạt mức trung bình (`0.75 <= F1 < 0.85`), **When** chạy `MetricEvaluator`, **Then** hệ thống chấm điểm bậc thang (partial credit) theo đúng ngưỡng cấu hình.
  3. **Given** bài toán phân loại đa lớp hoặc nhị phân, **When** đánh giá xong, **Then** hệ thống sinh ma trận nhầm lẫn (Confusion Matrix) giúp sinh viên quan sát lỗi phân lớp.

---

### User Story 2 - Xuất báo cáo chấm bài chuẩn JSON & Thống kê hiệu năng (Priority: P2)
Hệ thống CLI hỗ trợ xuất kết quả chấm dưới dạng JSON có cấu trúc (`--format json` hoặc `--output report.json`) gồm điểm số, thời gian thực thi, trạng thái sandbox (timeout/OOM), và log chi tiết để phục vụ tích hợp Web UI ở giai đoạn sau.

- **Acceptance Scenarios**:
  1. **Given** cờ `--format json`, **When** chạy CLI chấm bài, **Then** đầu ra là chuỗi JSON hợp lệ chứa `submission`, `assignment`, `status`, `score`, `max_score`, `execution_time_seconds`, `stdout`, `stderr`.
  2. **Given** đường dẫn `--output report.json`, **When** chạy chấm xong, **Then** hệ thống ghi file JSON ra đĩa mà vẫn giữ nguyên exit code phản ánh kết quả đạt/không đạt.

---

### User Story 3 - Bài tập mẫu 02: Phân loại KNN & Decision Tree (Priority: P3)
Cung cấp bộ bài tập mẫu 02 hoàn chỉnh gồm dữ liệu ẩn (`data/`), unit test hàm khoảng cách Euclidean và đánh giá Accuracy/F1 trên tập kiểm thử.

- **Acceptance Scenarios**:
  1. **Given** bài nộp đúng (`sample_correct.py` và `sample_correct.ipynb`), **When** chấm bài, **Then** đạt `100/100` điểm.
  2. **Given** bài nộp có mô hình dự đoán kém (`sample_low_f1.py`), **When** chấm bài, **Then** không đạt ngưỡng điểm yêu cầu và báo rõ giá trị F1/Accuracy thực tế.

---

## 2. Requirements (Yêu cầu chức năng & phi chức năng)

### Functional Requirements
- **FR-001**: Hỗ trợ tính các độ đo phân loại (`accuracy`, `precision`, `recall`, `f1`) và hồi quy (`mse`, `mae`, `r2`) với dung sai sai số $\epsilon$ (`np.isclose`).
- **FR-002**: Hỗ trợ chấm điểm bậc thang theo danh sách ngưỡng (Threshold Scoring) cho cả tiêu chí "càng lớn càng tốt" (Accuracy, F1, R2) và "càng nhỏ càng tốt" (MSE, MAE).
- **FR-003**: Sinh chuỗi định dạng ma trận nhầm lẫn (Confusion Matrix) dễ đọc trên terminal.
- **FR-004**: CLI hỗ trợ `--format [text|json]` và `--output <path>` kèm đo thời gian thực thi `execution_time_seconds`.
- **FR-005**: Cung cấp bộ Bài tập 02 (`assignments/02_knn_decision_tree/`) kèm dữ liệu mẫu tại `data/`.
