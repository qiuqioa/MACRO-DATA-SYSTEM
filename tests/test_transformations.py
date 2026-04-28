import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.analysis.transformations import (
    apply_transformation,
    transform_diff,
    transform_log,
    transform_pct_change,
    transform_standardize,
    transform_yoy,
)


def test_diff_transformation():
    series = pd.Series([1.0, 3.0, 6.0], name="x")
    result = transform_diff(series)
    assert pd.isna(result.iloc[0])
    assert result.iloc[1] == 2.0
    assert result.iloc[2] == 3.0


def test_pct_change_transformation():
    series = pd.Series([100.0, 110.0, 121.0], name="x")
    result = transform_pct_change(series)
    assert pytest.approx(result.iloc[1], rel=1e-6) == 10.0
    assert pytest.approx(result.iloc[2], rel=1e-6) == 10.0


def test_yoy_transformation_with_custom_periods():
    series = pd.Series([100.0, 105.0, 110.0, 120.0], name="x")
    result = transform_yoy(series, periods=2)
    assert pd.isna(result.iloc[0])
    assert pd.isna(result.iloc[1])
    assert pytest.approx(result.iloc[2], rel=1e-6) == 10.0


def test_zscore_transformation():
    series = pd.Series([1.0, 2.0, 3.0], name="x")
    result = transform_standardize(series)
    assert pytest.approx(float(result.mean()), abs=1e-8) == 0.0
    assert pytest.approx(float(result.std(ddof=0)), abs=1e-8) == 1.0


def test_log_transformation_warns_on_non_positive_values():
    series = pd.Series([1.0, 0.0, -1.0], name="x")
    with pytest.warns(UserWarning):
        result = transform_log(series)
    assert pd.isna(result.iloc[1])
    assert pd.isna(result.iloc[2])


def test_apply_transformation_names_output():
    df = pd.DataFrame({"sample_x": [1.0, 2.0, 3.0]})
    transformed = apply_transformation(df, "sample_x", "diff", periods=1)
    assert transformed.name == "diff_sample_x"
