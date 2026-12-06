# Bài tập 3: Xây dựng Pipeline phân lớp với Scikit-learn

## Yêu cầu

Tập dữ liệu thực tế chứa các giá trị bị khuyết (`NaN`) và có thang đo khác nhau giữa các đặc trưng. Sinh viên cần cài đặt hàm:

`build_and_predict(X_train, y_train, X_test)`:
- Sử dụng `sklearn.pipeline.Pipeline` kết hợp tối thiểu:
  1. Xử lý giá trị khuyết (`SimpleImputer`).
  2. Chuẩn hóa đặc trưng (`StandardScaler`).
  3. Mô hình phân lớp (ví dụ: `LogisticRegression` hoặc `RandomForestClassifier`).
- Đầu ra: Tuple `(pipeline, y_pred)` trong đó `pipeline` là đối tượng `sklearn.pipeline.Pipeline` đã huấn luyện và `y_pred` là vector nhãn dự đoán trên `X_test`.

## Tiêu chí chấm điểm (100 điểm)
- **Test 1 (30 điểm):** Kiểm tra đối tượng trả về là `sklearn.pipeline.Pipeline` hợp lệ.
- **Test 2 (70 điểm):** Đánh giá Macro F1-Score trên tập kiểm thử `data/test.csv`:
  - `F1 >= 0.85`: **70/70 điểm** (EXCELLENT)
  - `0.75 <= F1 < 0.85`: **50/70 điểm** (GOOD)
  - `0.65 <= F1 < 0.75`: **30/70 điểm** (PASS)
  - `F1 < 0.65`: **0/70 điểm** (BELOW_THRESHOLD)
