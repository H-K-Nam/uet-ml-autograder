# UET ML Autograder (`uet-ml-autograder`)

Hệ thống chấm bài tự động cho môn Học máy tại Trường Đại học Công nghệ — ĐHQGHN (VNU-UET).

Dự án giải quyết các bài toán đặc thù khi đánh giá mã nguồn Học máy:
* **Cô lập thực thi an toàn bằng Docker:** Ngắt kết nối mạng (`network_mode="none"`), giới hạn RAM/CPU, read-only mount `/sandbox`, và timeout độc lập.
* **Hỗ trợ song song `.py` và `.ipynb`:** Tự động bóc tách cell code theo tag (`grade` / `# GRADE_CELL` / `# BEGIN SOLUTION`) và lọc bỏ IPython magics (`%`, `!`).
* **Kiểm soát tính bất định:** Tự động tiêm `random.seed`, `np.random.seed` (và `torch.manual_seed` nếu có) theo `config.yaml` của từng bài tập.
* **Đánh giá định lượng & phân loại lỗi chi tiết:** Kết hợp Unit Test (`np.allclose`), đánh giá độ đo theo ngưỡng điểm (`Accuracy`, `Macro F1`, `MSE`, `MAE`, `R²`), đo Peak RAM, và phân biệt rõ `PASSED`, `COMPILATION_ERROR`, `RUNTIME_ERROR`, `WRONG_ANSWER`, `TIME_LIMIT_EXCEEDED`, `MEMORY_LIMIT_EXCEEDED`.

---

## Cấu trúc thư mục

```text
uet-ml-autograder/
├── assignments/                   # Bộ bài tập mẫu, dữ liệu và test suite
│   ├── 01_linear_regression/      # Bài 1: MSE, Normal Equation & Gradient Descent (NumPy)
│   ├── 02_knn_decision_tree/      # Bài 2: KNN & Decision Tree (Gini impurity, Macro F1)
│   └── 03_sklearn_pipeline/       # Bài 3: Scikit-learn Pipeline xử lý dữ liệu khuyết (NaN)
├── benchmarks/                    # Kết quả thực nghiệm tự động (results.json, summary.md)
├── docker/
│   └── Dockerfile.grader          # Image Sandbox (python:3.11-slim + thư viện ML, user grader)
├── scripts/
│   └── run_benchmark.py           # Script chạy benchmark độ trễ, Peak RAM và security probes
├── specs/                         # Đặc tả phát triển theo Spec-Driven Development (SDD)
├── src/
│   ├── extractor/                 # Bóc tách mã nguồn từ .ipynb và lọc magic commands
│   ├── evaluator/                 # Sinh runner.py, tiêm seed, tính metric và ngưỡng điểm
│   ├── sandbox/                   # Quản lý Docker container, giới hạn tài nguyên và OOM
│   ├── service/                   # Tầng dịch vụ dùng chung cho CLI và Web API
│   ├── web/                       # FastAPI backend (api.py) và Streamlit UI (app.py)
│   └── cli.py                     # Giao diện dòng lệnh
├── tests/                         # Bộ kiểm thử tự động (pytest)
├── pytest.ini
├── requirements.txt
└── README.md
```

---

## Yêu cầu môi trường

* **Hệ điều hành:** Windows 10/11, Linux, hoặc macOS
* **Python:** 3.10 trở lên
* **Docker (tùy chọn nếu chỉ chạy thử chế độ `--local`):** Docker Desktop (Windows/macOS) hoặc Docker Engine (Linux)

---

## Hướng dẫn cài đặt (Trên máy mới)

### Bước 1: Clone repository và tạo môi trường ảo

```bash
git clone https://github.com/H-K-Nam/uet-ml-autograder.git
cd uet-ml-autograder
python -m venv .venv
```

Kích hoạt môi trường ảo:
* **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`
* **Windows (CMD):** `.venv\Scripts\activate.bat`
* **Linux / macOS:** `source .venv/bin/activate`

### Bước 2: Cài đặt thư viện

```bash
pip install -r requirements.txt
```

### Bước 3: Kiểm tra nhanh bằng bộ test tự động

```bash
pytest -v
```

### Bước 4: Xây dựng Docker Image cho Sandbox *(khi chạy chế độ Docker)*

Đảm bảo Docker Desktop / Docker Engine đang chạy, sau đó build image:

```bash
docker build -t uet-ml-sandbox:latest -f docker/Dockerfile.grader .
```

---

## Hướng dẫn sử dụng

### 1. Chấm bài qua dòng lệnh (CLI)

**Chạy trong Docker Sandbox (mặc định, khuyến nghị khi chấm chính thức):**
```bash
python -m src.cli --submission assignments/01_linear_regression/sample_solution_correct.ipynb --assignment assignments/01_linear_regression
```

**Chạy nhanh ở chế độ cục bộ (`--local`, không cần bật Docker):**
```bash
python -m src.cli --submission assignments/02_knn_decision_tree/sample_correct.ipynb --assignment assignments/02_knn_decision_tree --local
```

**Xuất báo cáo dạng JSON có cấu trúc:**
```bash
python -m src.cli --submission assignments/03_sklearn_pipeline/sample_correct.ipynb --assignment assignments/03_sklearn_pipeline --local --format json --output report.json
```

### 2. Khởi chạy Giao diện Web & REST API

* **Cách 1 — Chạy đầy đủ 2 tầng (FastAPI + Streamlit):**
  Mở 2 terminal (đã kích hoạt `.venv`):
  ```bash
  # Terminal 1: Khởi chạy FastAPI Backend (cổng 8000, Swagger docs tại http://127.0.0.1:8000/docs)
  uvicorn src.web.api:app --reload

  # Terminal 2: Khởi chạy Streamlit Web UI (mặc định http://localhost:8501)
  streamlit run src/web/app.py
  ```
* **Cách 2 — Chạy nhanh chỉ với Streamlit:**
  Nếu không bật FastAPI, `streamlit run src/web/app.py` vẫn tự động hoạt động ở chế độ *Standalone Service*.

### 3. Chạy Benchmark thực nghiệm

```bash
python -m scripts.run_benchmark --runs 2 --local
```
Kết quả được lưu tại `benchmarks/results.json` và `benchmarks/summary.md`.
