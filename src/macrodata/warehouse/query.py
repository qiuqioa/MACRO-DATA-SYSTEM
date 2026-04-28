from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from macrodata.utils.paths import WAREHOUSE_DIR
from macrodata.warehouse.build_duckdb import DATABASE_PATH


DEFAULT_DATABASE_CANDIDATES = [
    WAREHOUSE_DIR / "macro.duckdb",
    DATABASE_PATH,
]


def get_existing_database_paths(candidates: list[Path] | None = None) -> list[Path]:
    database_candidates = candidates or DEFAULT_DATABASE_CANDIDATES
    return [path for path in database_candidates if path.exists()]


def query_metadata(sql: str, database_path: Path = DATABASE_PATH) -> pd.DataFrame:
    if not database_path.exists():
        return pd.DataFrame()
    with duckdb.connect(str(database_path), read_only=True) as con:
        return con.execute(sql).df()


def list_tables(database_path: Path) -> list[str]:
    if not database_path.exists():
        return []
    with duckdb.connect(str(database_path), read_only=True) as con:
        rows = con.execute("SHOW TABLES").fetchall()
    return [row[0] for row in rows]


def describe_table(database_path: Path, table_name: str) -> pd.DataFrame:
    if not database_path.exists():
        return pd.DataFrame()
    escaped = table_name.replace('"', '""')
    with duckdb.connect(str(database_path), read_only=True) as con:
        return con.execute(f'DESCRIBE "{escaped}"').df()


def query_table(database_path: Path, table_name: str, limit: int | None = None) -> pd.DataFrame:
    if not database_path.exists():
        return pd.DataFrame()
    escaped = table_name.replace('"', '""')
    limit_clause = f" LIMIT {int(limit)}" if limit is not None else ""
    sql = f'SELECT * FROM "{escaped}"{limit_clause}'
    with duckdb.connect(str(database_path), read_only=True) as con:
        return con.execute(sql).df()
