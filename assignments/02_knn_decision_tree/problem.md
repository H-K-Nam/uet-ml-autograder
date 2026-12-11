# Bài tập 2: Thuật toán K-Nearest Neighbors (KNN) và Cây quyết định (Decision Tree)

## Yêu cầu

Sinh viên cần cài đặt hai thuật toán phân loại kinh điển bằng thư viện NumPy (không dùng mô hình có sẵn của `sklearn`):

1. `euclidean_distance(x1, x2)` (**20 điểm**):
   - Đầu ra: Khoảng cách Euclid giữa hai vector `x1`, `x2` (dạng `float`).

2. `gini_impurity(y)` (**20 điểm**):
   - Tham số: Vector nhãn `y`.
   - Công thức: $G(y) = 1 - \sum_{c} p_c^2$.
   - Đầu ra: Độ bất thuần Gini dạng `float` (trả về `0.0` nếu mảng rỗng).

3. `predict_knn(X_train, y_train, X_test, k=5)` (**30 điểm**):
   - Dự đoán nhãn cho tập `X_test` bằng thuật toán KNN dựa trên `euclidean_distance`.

4. `predict_decision_tree(X_train, y_train, X_test, max_depth=3)` (**30 điểm**):
   - Huấn luyện cây quyết định CART sử dụng `gini_impurity` với độ sâu tối đa `max_depth` và dự đoán nhãn cho `X_test`.

## Tiêu chí chấm điểm (100 điểm)
- **Test 1 (20 điểm):** Kiểm tra hàm `euclidean_distance` ($\epsilon = 10^{-5}$).
- **Test 2 (20 điểm):** Kiểm tra hàm `gini_impurity` ($\epsilon = 10^{-5}$).
- **Test 3 (30 điểm):** Đánh giá Macro F1-Score của `predict_knn` trên `data/test.csv` (`>= 0.80`: 30đ, `>= 0.70`: 20đ, `>= 0.60`: 10đ).
- **Test 4 (30 điểm):** Đánh giá Macro F1-Score của `predict_decision_tree` trên `data/test.csv` (`>= 0.75`: 30đ, `>= 0.65`: 20đ, `>= 0.55`: 10đ).
