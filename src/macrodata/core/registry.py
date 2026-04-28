from pathlib import Path
from typing import Any

import pandas as pd

from macrodata.core.config_loader import (
    load_chapters_config,
    load_data_format_config,
    load_indicator_config,
    load_release_calendar,
    load_sources_config,
    resolve_path,
)


def _records_to_dataframe(records: list[dict[str, Any]]) -> pd.DataFrame:
    return pd.DataFrame(records) if records else pd.DataFrame()


def _stringify_nested(record: dict[str, Any]) -> dict[str, Any]:
    normalized = {}
    for key, value in record.items():
        if isinstance(value, (list, dict)):
            normalized[key] = str(value)
        else:
            normalized[key] = value
    return normalized


def get_chapter_registry(as_dataframe: bool = True) -> pd.DataFrame | list[dict[str, Any]]:
    records = load_chapters_config().get("chapters", [])
    return _records_to_dataframe(records) if as_dataframe else records


def get_indicator_registry(as_dataframe: bool = True) -> pd.DataFrame | list[dict[str, Any]]:
    chapters = load_chapters_config().get("chapters", [])
    records: list[dict[str, Any]] = []
    for chapter in chapters:
        config_path = chapter.get("indicator_config")
        if not config_path:
            continue
        indicator_config = load_indicator_config(config_path)
        for item in indicator_config.get("indicators", []):
            records.append(_stringify_nested(item))
    return _records_to_dataframe(records) if as_dataframe else records


def get_source_registry(as_dataframe: bool = True) -> pd.DataFrame | list[dict[str, Any]]:
    records = [_stringify_nested(item) for item in load_sources_config().get("sources", [])]
    return _records_to_dataframe(records) if as_dataframe else records


def get_data_format_registry(as_dataframe: bool = True) -> pd.DataFrame | list[dict[str, Any]]:
    chapters = load_chapters_config().get("chapters", [])
    records: list[dict[str, Any]] = []
    for chapter in chapters:
        config_path = chapter.get("data_format_config")
        if not config_path:
            continue
        format_config = load_data_format_config(config_path)
        for item in format_config.get("data_formats", []):
            records.append(_stringify_nested(item))
    return _records_to_dataframe(records) if as_dataframe else records


def get_release_rule_registry(as_dataframe: bool = True) -> pd.DataFrame | list[dict[str, Any]]:
    records = [_stringify_nested(item) for item in load_release_calendar().get("release_rules", [])]
    return _records_to_dataframe(records) if as_dataframe else records


def get_chapter_note_path(chapter_id: str) -> Path | None:
    for chapter in load_chapters_config().get("chapters", []):
        if chapter.get("chapter_id") == chapter_id:
            return resolve_path(chapter["note_path"])
    return None
