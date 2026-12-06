# Feature Specification: Assignment 03 & Empirical Benchmarking

**Feature**: `004-benchmark-assignment03`  
**Milestone**: Tuần 6 (Bài tập 03 & Đo đạc thực nghiệm phục vụ báo cáo khoa học)  
**Created**: 2026-12-04  
**Status**: Approved  

---

## 1. User Scenarios & Testing

### User Story 1 - Bài tập 03: Xây dựng Pipeline phân lớp với Scikit-learn (Priority: P1)
Sinh viên xây dựng `sklearn.pipeline.Pipeline` (gồm bước chuẩn hóa `StandardScaler` hoặc `SimpleImputer` + bộ phân lớp) trên tập dữ liệu thực tế có giá trị khuyết (`NaN`) và phân bố lệch.

### User Story 2 - Thu thập số liệu thực nghiệm tự động (Priority: P2)
Script `scripts/run_benchmark.py` tự động chạy chấm điểm lặp lại trên cả 3 bài tập mẫu (cả `.py` và `.ipynb`), ghi nhận thời gian thực thi trung bình, độ lệch chuẩn, trạng thái đúng/sai/timeout, và xuất kết quả ra file JSON/Markdown (`benchmarks/results.json`, `benchmarks/summary.md`) để đưa trực tiếp vào báo cáo khoa học.
