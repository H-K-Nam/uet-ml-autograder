# Benchmark Results Summary

| Assignment | Submission | Mode | Status | Score | Mean Time (s) | Peak RAM (MB) |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| `01_linear_regression` | `sample_solution_correct.py` | local | `PASSED` | 100/100 | 0.404 ± 0.268 | 0.986 |
| `01_linear_regression` | `sample_solution_correct.ipynb` | local | `PASSED` | 100/100 | 0.19 ± 0.003 | 0.986 |
| `01_linear_regression` | `sample_solution_wrong.py` | local | `WRONG_ANSWER` | 0/100 | 0.151 ± 0.0 | 0.984 |
| `01_linear_regression` | `sample_solution_timeout.py` | local | `TIME_LIMIT_EXCEEDED` | 0/100 | 3.01 ± 0.004 | N/A |
| `02_knn_decision_tree` | `sample_correct.py` | local | `PASSED` | 100/100 | 4.605 ± 0.019 | 86.551 |
| `02_knn_decision_tree` | `sample_correct.ipynb` | local | `PASSED` | 100/100 | 4.631 ± 0.061 | 86.552 |
| `02_knn_decision_tree` | `sample_low_f1.py` | local | `WRONG_ANSWER` | 40/100 | 4.341 ± 0.072 | 86.553 |
| `03_sklearn_pipeline` | `sample_correct.py` | local | `PASSED` | 100/100 | 5.178 ± 0.024 | 93.699 |
| `03_sklearn_pipeline` | `sample_correct.ipynb` | local | `PASSED` | 100/100 | 5.201 ± 0.062 | 93.699 |
| `03_sklearn_pipeline` | `sample_no_preprocessing.py` | local | `WRONG_ANSWER` | 0/100 | 4.424 ± 0.023 | 90.054 |

## Security & Robustness Probes

| Probe | Expected | Actual | Result |
| :--- | :--- | :--- | :---: |
| Syntax Error Rejection | `COMPILATION_ERROR` | `COMPILATION_ERROR` | **PASS** |
| Runtime Crash Containment | `RUNTIME_ERROR` | `RUNTIME_ERROR` | **PASS** |
