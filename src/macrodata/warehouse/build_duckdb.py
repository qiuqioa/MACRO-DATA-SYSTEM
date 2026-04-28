from pathlib import Path

import duckdb

from macrodata.core.registry import (
    get_chapter_registry,
    get_data_format_registry,
    get_indicator_registry,
    get_release_rule_registry,
    get_source_registry,
)
from macrodata.utils.paths import WAREHOUSE_DIR


DATABASE_PATH = WAREHOUSE_DIR / "macro_metadata.duckdb"


def ensure_warehouse_dir() -> Path:
    WAREHOUSE_DIR.mkdir(parents=True, exist_ok=True)
    return WAREHOUSE_DIR


def create_empty_database(database_path: Path = DATABASE_PATH) -> Path:
    ensure_warehouse_dir()
    with duckdb.connect(str(database_path)):
        pass
    return database_path


def create_metadata_tables(database_path: Path = DATABASE_PATH) -> Path:
    ensure_warehouse_dir()
    tables = {
        "chapters": get_chapter_registry(),
        "indicators": get_indicator_registry(),
        "sources": get_source_registry(),
        "data_formats": get_data_format_registry(),
        "release_rules": get_release_rule_registry(),
    }
    with duckdb.connect(str(database_path)) as con:
        for table_name, dataframe in tables.items():
            con.execute(f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM dataframe")
    return database_path
