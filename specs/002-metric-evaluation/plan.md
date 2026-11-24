# Implementation Plan: Metric-Based Evaluation & Assignment 02

**Feature**: `002-metric-evaluation`  
**Milestone**: Tuần 3-4  
**Spec Reference**: [spec.md](file:///d:/uet-ml-autograder/specs/002-metric-evaluation/spec.md)  
**Constitution Reference**: [constitution.md](file:///d:/uet-ml-autograder/.specify/memory/constitution.md)  

---

## 1. Technical Context

- **Language**: Python 3.10+
- **Libraries**: `numpy`, `scikit-learn`, `pydantic` (hoặc `dataclasses`), `click`, `json`
- **Integration**: Tương thích chạy độc lập trong cả container Docker (`uet-ml-sandbox:latest`) và chế độ `--local`.

---

## 2. Component Design

1. **`src/evaluator/metric_evaluator.py`**:
   - Lớp `ThresholdRule(min_value / max_value, points, label)`: Định nghĩa từng mức điểm bậc thang.
   - Hàm `compute_classification_metrics(y_true, y_pred, average="macro")`: Trả về dict gồm `accuracy`, `precision`, `recall`, `f1`.
   - Hàm `compute_regression_metrics(y_true, y_pred)`: Trả về dict gồm `mse`, `mae`, `r2`.
   - Hàm `score_by_thresholds(value, rules, higher_is_better=True)`: Trả về điểm đạt được và nhãn đánh giá.
   - Hàm `format_confusion_matrix(y_true, y_pred, labels=None)`: Trả về bảng ma trận nhầm lẫn dạng text.
2. **`src/evaluator/runner_generator.py`**:
   - Giữ nguyên khả năng tạo `runner.py` độc lập để chạy trong Docker Sandbox (vì bên trong container chỉ mount thư mục tạm `/sandbox`, cần đảm bảo `test_suite.py` có thể import `scikit-learn` / `numpy` sẵn có trong image hoặc sử dụng hàm tiện ích nhúng).
3. **`src/cli.py`**:
   - Thêm đo thời gian thực thi (`time.perf_counter()`).
   - Bổ sung phân tích điểm số (`Final Score: X/Y`) từ `stdout` của test suite để đưa vào JSON report.
   - Thêm tùy chọn `--format` (`text` | `json`) và `--output` (lưu file JSON).
4. **`assignments/02_knn_decision_tree/`**:
   - `data/train.csv`, `data/test.csv`: Dữ liệu phân loại 3 lớp sinh từ `sklearn.datasets` (tách sẵn, cố định seed=42).
   - `problem.md`: Yêu cầu cài đặt `euclidean_distance` và lớp/hàm phân loại `KNNClassifier` (hoặc `fit_predict_knn`).
   - `tests/test_suite.py`: Test 1 kiểm tra `euclidean_distance` (30 điểm), Test 2 đánh giá F1/Accuracy trên `data/test.csv` (70 điểm) kèm in Confusion Matrix.
