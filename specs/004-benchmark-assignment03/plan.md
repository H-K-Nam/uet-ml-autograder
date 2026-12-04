# Implementation Plan: Assignment 03 & Empirical Benchmarking

**Feature**: `004-benchmark-assignment03`  
**Milestone**: Tuần 6  

## Component Design
1. **`assignments/03_sklearn_pipeline/`**:
   - `data/train.csv`, `data/test.csv`: Dữ liệu phân lớp nhị phân có chứa giá trị thiếu (`NaN`) nhằm kiểm tra khả năng tiền xử lý bằng `Pipeline`.
   - `problem.md`: Yêu cầu cài đặt `build_and_predict(X_train, y_train, X_test)` trả về dự đoán và đối tượng `Pipeline`.
   - `tests/test_suite.py`: Kiểm tra kiểu `Pipeline` (30 điểm) + đánh giá ROC-AUC / Macro F1 theo ngưỡng điểm (70 điểm).
   - `sample_correct.py`, `sample_correct.ipynb`, `sample_no_preprocessing.py`.
2. **`scripts/run_benchmark.py`**:
   - Chạy lặp `N` lần qua `grade_submission(...)` trên các bài tập mẫu, đo `mean`, `min`, `max` execution time, kiểm thử trường hợp timeout, và xuất `benchmarks/results.json` + `benchmarks/summary.md`.
