from __future__ import annotations

import warnings

import numpy as np
import pandas as pd


def transform_level(series: pd.Series) -> pd.Series:
    transformed = pd.to_numeric(series, errors="coerce").copy()
    transformed.name = series.name
    return transformed


def transform_log(series: pd.Series) -> pd.Series:
    numeric = pd.to_numeric(series, errors="coerce")
    transformed = pd.Series(np.nan, index=series.index, dtype="float64")
    valid_mask = numeric > 0
    if (~valid_mask & numeric.notna()).any():
        warnings.warn("Log transformation found non-positive values; those observations were set to NaN.", stacklevel=2)
    transformed.loc[valid_mask] = np.log(numeric.loc[valid_mask])
    transformed.name = series.name
    return transformed


def transform_diff(series: pd.Series, periods: int = 1) -> pd.Series:
    transformed = pd.to_numeric(series, errors="coerce").diff(periods=periods)
    transformed.name = series.name
    return transformed


def transform_log_diff(series: pd.Series, periods: int = 1) -> pd.Series:
    logged = transform_log(series)
    transformed = logged.diff(periods=periods)
    transformed.name = series.name
    return transformed


def transform_pct_change(series: pd.Series, periods: int = 1) -> pd.Series:
    transformed = pd.to_numeric(series, errors="coerce").pct_change(periods=periods, fill_method=None) * 100.0
    transformed.name = series.name
    return transformed


def transform_yoy(series: pd.Series, periods: int = 12) -> pd.Series:
    transformed = transform_pct_change(series, periods=periods)
    transformed.name = series.name
    return transformed


def transform_qoq(series: pd.Series, periods: int = 1) -> pd.Series:
    transformed = transform_pct_change(series, periods=periods)
    transformed.name = series.name
    return transformed


def transform_standardize(series: pd.Series) -> pd.Series:
    numeric = pd.to_numeric(series, errors="coerce")
    std = numeric.std(ddof=0)
    if std == 0 or pd.isna(std):
        transformed = pd.Series(np.nan, index=series.index, dtype="float64")
    else:
        transformed = (numeric - numeric.mean()) / std
    transformed.name = series.name
    return transformed


def apply_transformation(
    df: pd.DataFrame,
    column: str,
    method: str,
    periods: int | None = None,
) -> pd.Series:
    series = df[column]
    normalized_method = method.lower()

    if normalized_method == "level":
        transformed = transform_level(series)
        new_name = column
    elif normalized_method == "log":
        transformed = transform_log(series)
        new_name = f"log_{column}"
    elif normalized_method == "diff":
        transformed = transform_diff(series, periods=periods or 1)
        new_name = f"diff_{column}"
    elif normalized_method == "log_diff":
        transformed = transform_log_diff(series, periods=periods or 1)
        new_name = f"log_diff_{column}"
    elif normalized_method == "pct_change":
        transformed = transform_pct_change(series, periods=periods or 1)
        new_name = f"pct_change_{column}"
    elif normalized_method == "yoy":
        transformed = transform_yoy(series, periods=periods or 12)
        new_name = f"yoy_{column}"
    elif normalized_method == "qoq":
        transformed = transform_qoq(series, periods=periods or 1)
        new_name = f"qoq_{column}"
    elif normalized_method in {"zscore", "standardize"}:
        transformed = transform_standardize(series)
        new_name = f"zscore_{column}"
    else:
        raise ValueError(f"Unsupported transformation method: {method}")

    transformed = transformed.rename(new_name)
    return transformed
