"""Generates isolated runner script with seed injection and test assertions."""
from pathlib import Path


def generate_runner_code(
    extracted_student_code: str,
    test_code: str,
    random_seed: int = 42,
) -> str:
    """
    Wrap student code with seed injection and test verification into a single runner.
    """
    header = f"""# Auto-generated grading runner
import atexit
import sys
import random
import tracemalloc
import numpy as np

tracemalloc.start()


def _uet_report_peak_memory():
    _, peak = tracemalloc.get_traced_memory()
    print(f"__UET_PEAK_MEM_MB__:{{peak / (1024 * 1024):.3f}}")


atexit.register(_uet_report_peak_memory)

# Seed injection for reproducibility
random.seed({random_seed})
np.random.seed({random_seed})
try:
    import torch
    torch.manual_seed({random_seed})
except ImportError:
    pass

# ----------------- STUDENT SUBMISSION -----------------
"""
    middle = f"""
# ----------------- TEST VERIFICATION -----------------
"""
    return header + extracted_student_code + middle + test_code
