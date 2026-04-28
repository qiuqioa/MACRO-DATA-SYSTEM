import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.analysis.dataset_builder import (
    build_regression_dataset,
    drop_missing_for_regression,
    infer_numeric_columns,
    infer_time_column,
)


def test_infer_time_column_detects_common_time_names():
    df = pd.DataFrame({"time": ["2024-01-01", "2024-02-01"], "value": [1, 2]})
    assert infer_time_column(df) == "time"


def test_infer_numeric_columns_detects_numeric_fields():
    df = pd.DataFrame({"time": ["2024-01-01", "2024-02-01"], "x1": [1.0, 2.0], "name": ["a", "b"]})
    assert infer_numeric_columns(df) == ["x1"]


def test_drop_missing_for_regression_removes_incomplete_rows():
    df = pd.DataFrame({"y": [1.0, None, 3.0], "x1": [1.0, 2.0, None]})
    cleaned = drop_missing_for_regression(df, y_col="y", x_cols=["x1"])
    assert len(cleaned) == 1


def test_build_regression_dataset_keeps_sample_counts():
    df = pd.DataFrame(
        {
            "time": ["2024-01-01", "2024-02-01", "2024-03-01"],
            "y": [1.0, None, 3.0],
            "x1": [1.0, 2.0, 3.0],
        }
    )
    bundle = build_regression_dataset(df, y_col="y", x_cols=["x1"], time_col="time")
    assert bundle["original_n"] == 3
    assert bundle["aligned_n"] == 3
    assert bundle["regression_n"] == 2
