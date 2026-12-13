# Benchmark Results Summary

| Assignment | Submission | Mode | Status | Score | Mean Time (s) | Peak RAM (MB) |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| `01_linear_regression` | `sample_solution_correct.py` | docker | `PASSED` | 100/100 | 0.861 ± 0.15 | 0.007 |
| `01_linear_regression` | `sample_solution_correct.ipynb` | docker | `PASSED` | 100/100 | 0.722 ± 0.026 | 0.007 |
| `01_linear_regression` | `sample_solution_wrong.py` | docker | `WRONG_ANSWER` | 0/100 | 0.681 ± 0.001 | 0.012 |
| `01_linear_regression` | `sample_solution_timeout.py` | docker | `TIME_LIMIT_EXCEEDED` | 0/100 | 3.282 ± 0.008 | N/A |
| `02_knn_decision_tree` | `sample_correct.py` | docker | `PASSED` | 100/100 | 3.866 ± 0.364 | 34.535 |
| `02_knn_decision_tree` | `sample_correct.ipynb` | docker | `PASSED` | 100/100 | 3.598 ± 0.102 | 34.538 |
| `02_knn_decision_tree` | `sample_low_f1.py` | docker | `WRONG_ANSWER` | 40/100 | 3.115 ± 0.007 | 34.537 |
| `03_sklearn_pipeline` | `sample_correct.py` | docker | `PASSED` | 100/100 | 4.927 ± 0.223 | 59.97 |
| `03_sklearn_pipeline` | `sample_correct.ipynb` | docker | `PASSED` | 100/100 | 4.755 ± 0.011 | 59.972 |
| `03_sklearn_pipeline` | `sample_no_preprocessing.py` | docker | `WRONG_ANSWER` | 0/100 | 3.202 ± 0.034 | 37.515 |

## Security & Robustness Probes

| Probe | Expected | Actual | Result |
| :--- | :--- | :--- | :---: |
| Syntax Error Rejection | `COMPILATION_ERROR` | `COMPILATION_ERROR` | **PASS** |
| Runtime Crash Containment | `RUNTIME_ERROR` | `RUNTIME_ERROR` | **PASS** |
| Docker Network Isolation (network_mode=none) | `BLOCKED` | `BLOCKED: URLError` | **PASS** |
| Docker Read-Only Mount (/sandbox ro) | `BLOCKED` | `BLOCKED: OSError` | **PASS** |
