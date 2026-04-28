from __future__ import annotations

import re

import pandas as pd


TIME_COLUMN_CANDIDATES = [
    "time",
    "date",
    "datetime",
    "period",
    "year_month",
    "yearmonth",
    "month",
    "quarter",
    "year",
    "observation_date",
]


def parse_time_series(series: pd.Series) -> pd.Series:
    if pd.api.types.is_datetime64_any_dtype(series):
        return pd.to_datetime(series, errors="coerce")

    string_values = series.astype("string").str.strip()
    parsed = pd.to_datetime(string_values, errors="coerce")
    if parsed.notna().mean() >= 0.8:
        return parsed

    quarter_pattern = string_values.str.match(r"^\d{4}[-_/ ]?Q[1-4]$", na=False)
    if quarter_pattern.any():
        normalized = string_values.str.replace("-", "", regex=False).str.replace("_", "", regex=False).str.replace(" ", "", regex=False)
        quarter_series = pd.Series(pd.NaT, index=series.index, dtype="datetime64[ns]")
        quarter_series.loc[quarter_pattern] = pd.PeriodIndex(normalized.loc[quarter_pattern], freq="Q").to_timestamp(how="end")
        return quarter_series

    year_only_pattern = string_values.str.match(r"^\d{4}$", na=False)
    if year_only_pattern.any():
        year_series = pd.Series(pd.NaT, index=series.index, dtype="datetime64[ns]")
        year_series.loc[year_only_pattern] = pd.to_datetime(string_values.loc[year_only_pattern] + "-01-01", errors="coerce")
        return year_series

    compact_month_pattern = string_values.str.match(r"^\d{6}$", na=False)
    if compact_month_pattern.any():
        month_series = pd.Series(pd.NaT, index=series.index, dtype="datetime64[ns]")
        month_series.loc[compact_month_pattern] = pd.to_datetime(string_values.loc[compact_month_pattern], format="%Y%m", errors="coerce")
        return month_series

    return parsed


def infer_time_column_name(df: pd.DataFrame) -> str | None:
    lowered = {column.lower(): column for column in df.columns}
    for candidate in TIME_COLUMN_CANDIDATES:
        if candidate in lowered:
            return lowered[candidate]

    normalized_candidates = {re.sub(r"[^a-z0-9]", "", item) for item in TIME_COLUMN_CANDIDATES}
    for column in df.columns:
        normalized_name = re.sub(r"[^a-z0-9]", "", column.lower())
        if normalized_name in normalized_candidates:
            return column

    for column in df.columns:
        parsed = parse_time_series(df[column])
        if parsed.notna().mean() >= 0.8:
            return column
    return None


def infer_numeric_column_names(df: pd.DataFrame, min_non_na_ratio: float = 0.5) -> list[str]:
    numeric_columns: list[str] = []
    for column in df.columns:
        series = df[column]
        if pd.api.types.is_numeric_dtype(series):
            numeric_columns.append(column)
            continue

        converted = pd.to_numeric(series, errors="coerce")
        non_missing = series.notna().sum()
        if non_missing == 0:
            continue
        if converted.notna().sum() / non_missing >= min_non_na_ratio:
            numeric_columns.append(column)
    return numeric_columns
