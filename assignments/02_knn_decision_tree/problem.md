# Bài tập 2: Thuật toán K-Nearest Neighbors (KNN) và Đánh giá Phân loại

## Yêu cầu

Sinh viên cần cài đặt thuật toán phân loại K-Nearest Neighbors (KNN) bằng thư viện NumPy (không dùng `KNeighborsClassifier` có sẵn của `sklearn`):

1. `euclidean_distance(x1, x2)`:
   - Tham số: `x1`, `x2` là hai vector đặc trưng dạng `numpy array` cùng kích thước.
   - Đầu ra: Khoảng cách Euclid giữa hai vector (dạng `float`).

2. `predict_knn(X_train, y_train, X_test, k=5)`:
   - Tham số:
     - `X_train`: Ma trận đặc trưng tập huấn luyện cỡ `(N_train, D)`.
     - `y_train`: Vector nhãn tập huấn luyện cỡ `(N_train,)` (giá trị nguyên `0, 1, 2`).
     - `X_test`: Ma trận đặc trưng tập kiểm thử cỡ `(N_test, D)`.
     - `k`: Số lượng láng giềng gần nhất (mặc định `k=5`).
   - Đầu ra: Vector nhãn dự đoán `y_pred` cỡ `(N_test,)`.

## Tiêu chí chấm điểm (100 điểm)
- **Test 1 (30 điểm):** Kiểm tra hàm `euclidean_distance` với sai số cho phép $\epsilon = 10^{-5}$.
- **Test 2 (70 điểm):** Đánh giá mô hình trên tập dữ liệu kiểm thử ẩn `data/test.csv` theo **Macro F1-Score**:
  - `F1 >= 0.80`: **70/70 điểm** (EXCELLENT)
  - `0.70 <= F1 < 0.80`: **50/70 điểm** (GOOD)
  - `0.60 <= F1 < 0.70`: **30/70 điểm** (PASS)
  - `F1 < 0.60`: **0/70 điểm** (BELOW_THRESHOLD)
