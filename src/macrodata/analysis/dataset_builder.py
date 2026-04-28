from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from macrodata.utils.dataframe_utils import (
    infer_numeric_column_names,
    infer_time_column_name,
    parse_time_series,
)
from macrodata.utils.paths import DATA_DIR, WAREHOUSE_DIR
from macrodata.warehouse.query import get_existing_database_paths, list_tables, query_table


PROCESSED_DIR = DATA_DIR / "processed"
SAMPLE_DIR = DATA_DIR / "sample"
WAREHOUSE_DB_CANDIDATES = [
    WAREHOUSE_DIR / "macro.duckdb",
    WAREHOUSE_DIR / "macro_metadata.duckdb",
]
EXCLUDED_WAREHOUSE_TABLES = {
    "chapters",
    "indicators",
    "sources",
    "data_formats",
    "release_rules",
}


def discover_available_datasets() -> list[dict[str, Any]]:
    datasets: list[dict[str, Any]] = []

    for database_path in get_existing_database_paths(WAREHOUSE_DB_CANDIDATES):
        for table_name in list_tables(database_path):
            if table_name in EXCLUDED_WAREHOUSE_TABLES:
                continue
            preview = query_table(database_path, table_name, limit=5000)
            if not _looks_like_regression_dataset(preview):
                continue
            datasets.append(
                {
                    "dataset_id": f"duckdb::{database_path.as_posix()}::{table_name}",
                    "label": f"{table_name} (DuckDB)",
                    "source_type": "duckdb",
                    "database_path": str(database_path),
                    "table_name": table_name,
                    "rows": len(preview),
                    "time_col": infer_time_column(preview),
                    "numeric_cols": infer_numeric_columns(preview),
                    "is_real_data": True,
                    "is_sample_data": False,
                }
            )

    processed_files = sorted(
        [
            path
            for path in PROCESSED_DIR.rglob("*")
            if path.is_file() and path.suffix.lower() in {".csv", ".parquet"}
        ]
    )
    for path in processed_files:
        preview = _read_file(path)
        if not _looks_like_regression_dataset(preview):
            continue
        datasets.append(
            {
                "dataset_id": f"file::{path.as_posix()}",
                "label": f"{path.stem} ({path.suffix.lower().lstrip('.')})",
                "source_type": "file",
                "path": str(path),
                "rows": len(preview),
                "time_col": infer_time_column(preview),
                "numeric_cols": infer_numeric_columns(preview),
                "is_real_data": True,
                "is_sample_data": False,
            }
        )

    if datasets:
        return datasets

    sample_path = SAMPLE_DIR / "regression_sample.csv"
    if sample_path.exists():
        preview = _read_file(sample_path)
        datasets.append(
            {
                "dataset_id": f"sample::{sample_path.as_posix()}",
                "label": "regression_sample (sample)",
                "source_type": "sample",
                "path": str(sample_path),
                "rows": len(preview),
                "time_col": infer_time_column(preview),
                "numeric_cols": infer_numeric_columns(preview),
                "is_real_data": False,
                "is_sample_data": True,
            }
        )
        return datasets

    datasets.append(
        {
            "dataset_id": "generated::sample_auto",
            "label": "auto_generated_sample",
            "source_type": "generated",
            "rows": 36,
            "time_col": "time",
            "numeric_cols": ["sample_y", "sample_x1", "sample_x2"],
            "is_real_data": False,
            "is_sample_data": True,
        }
    )
    return datasets


def load_dataset(dataset_id_or_path: str | Path | dict[str, Any]) -> pd.DataFrame:
    descriptor = _resolve_dataset_descriptor(dataset_id_or_path)

    if descriptor["source_type"] == "duckdb":
        df = query_table(Path(descriptor["database_path"]), descriptor["table_name"])
    elif descriptor["source_type"] in {"file", "sample"}:
        df = _read_file(Path(descriptor["path"]))
    elif descriptor["source_type"] == "generated":
        df = _generate_sample_dataframe()
    else:
        raise ValueError(f"Unsupported dataset source type: {descriptor['source_type']}")

    df = df.copy()
    df.attrs["dataset_meta"] = descriptor
    return df


def infer_time_column(df: pd.DataFrame) -> str | None:
    return infer_time_column_name(df)


def infer_numeric_columns(df: pd.DataFrame) -> list[str]:
    return infer_numeric_column_names(df)


def align_by_time(df: pd.DataFrame, selected_columns: list[str], time_col: str) -> pd.DataFrame:
    columns = [time_col, *selected_columns]
    aligned = df.loc[:, [column for column in columns if column in df.columns]].copy()
    parsed_time = parse_time_series(aligned[time_col])
    if parsed_time.notna().any():
        aligned[time_col] = parsed_time
        aligned = aligned.dropna(subset=[time_col]).sort_values(time_col)
    else:
        aligned = aligned.sort_values(time_col)
    return aligned.reset_index(drop=True)


def drop_missing_for_regression(df: pd.DataFrame, y_col: str, x_cols: list[str]) -> pd.DataFrame:
    required_columns = [y_col, *x_cols]
    return df.dropna(subset=required_columns).reset_index(drop=True)


def build_regression_dataset(
    df: pd.DataFrame,
    y_col: str,
    x_cols: list[str],
    time_col: str | None = None,
    start: str | pd.Timestamp | None = None,
    end: str | pd.Timestamp | None = None,
) -> dict[str, Any]:
    if not x_cols:
        raise ValueError("At least one explanatory variable is required.")

    original_n = len(df)
    selected_columns = [y_col, *x_cols]

    if time_col:
        prepared = align_by_time(df, selected_columns, time_col)
    else:
        prepared = df.loc[:, selected_columns].copy()

    for column in selected_columns:
        prepared[column] = pd.to_numeric(prepared[column], errors="coerce")

    if time_col and time_col in prepared.columns and prepared[time_col].notna().any():
        if start is not None:
            prepared = prepared.loc[prepared[time_col] >= pd.to_datetime(start)]
        if end is not None:
            prepared = prepared.loc[prepared[time_col] <= pd.to_datetime(end)]
        prepared = prepared.reset_index(drop=True)

    aligned_n = len(prepared)
    regression_data = drop_missing_for_regression(prepared, y_col, x_cols)
    regression_n = len(regression_data)

    return {
        "data": regression_data,
        "prepared_data": prepared,
        "original_n": original_n,
        "aligned_n": aligned_n,
        "regression_n": regression_n,
        "dropped_missing_n": aligned_n - regression_n,
        "time_col": time_col,
        "y_col": y_col,
        "x_cols": x_cols,
    }


def _looks_like_regression_dataset(df: pd.DataFrame) -> bool:
    if df.empty:
        return False
    numeric_columns = infer_numeric_columns(df)
    return len(numeric_columns) >= 2


def _resolve_dataset_descriptor(dataset_id_or_path: str | Path | dict[str, Any]) -> dict[str, Any]:
    if isinstance(dataset_id_or_path, dict):
        return dataset_id_or_path

    if isinstance(dataset_id_or_path, Path):
        return {
            "dataset_id": f"file::{dataset_id_or_path.as_posix()}",
            "source_type": "file",
            "path": str(dataset_id_or_path),
        }

    text_value = str(dataset_id_or_path)
    candidate_path = Path(text_value)
    if candidate_path.exists():
        return {
            "dataset_id": f"file::{candidate_path.as_posix()}",
            "source_type": "file",
            "path": str(candidate_path),
        }

    if text_value.startswith("duckdb::"):
        _, database_path, table_name = text_value.split("::", maxsplit=2)
        return {
            "dataset_id": text_value,
            "source_type": "duckdb",
            "database_path": database_path,
            "table_name": table_name,
        }
    if text_value.startswith("file::") or text_value.startswith("sample::"):
        source_type, path = text_value.split("::", maxsplit=1)
        return {
            "dataset_id": text_value,
            "source_type": source_type,
            "path": path,
        }
    if text_value.startswith("generated::"):
        return {
            "dataset_id": text_value,
            "source_type": "generated",
        }

    for descriptor in discover_available_datasets():
        if descriptor["dataset_id"] == text_value:
            return descriptor

    raise FileNotFoundError(f"Unknown dataset identifier: {dataset_id_or_path}")


def _read_file(path: Path) -> pd.DataFrame:
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path)
    if path.suffix.lower() == ".parquet":
        return pd.read_parquet(path)
    raise ValueError(f"Unsupported file format: {path.suffix}")


def _generate_sample_dataframe() -> pd.DataFrame:
    rng = np.random.default_rng(42)
    periods = pd.date_range("2021-01-01", periods=36, freq="MS")
    trend = np.linspace(0.0, 10.0, num=36)
    sample_x1 = 50 + trend + rng.normal(0.0, 1.5, size=36)
    sample_x2 = 100 - 0.5 * trend + rng.normal(0.0, 2.0, size=36)
    sample_y = 10 + 0.8 * sample_x1 - 0.2 * sample_x2 + rng.normal(0.0, 1.0, size=36)
    return pd.DataFrame(
        {
            "time": periods,
            "sample_y": sample_y,
            "sample_x1": sample_x1,
            "sample_x2": sample_x2,
        }
    )
