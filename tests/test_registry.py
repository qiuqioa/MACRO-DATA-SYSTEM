import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.core.registry import (
    get_chapter_registry,
    get_data_format_registry,
    get_indicator_registry,
)


def test_get_chapter_registry_returns_dataframe():
    chapters = get_chapter_registry()
    assert isinstance(chapters, pd.DataFrame)
    assert not chapters.empty


def test_placeholder_indicator_config_can_be_read():
    indicators = get_indicator_registry()
    assert "example_placeholder" in indicators["indicator_id"].tolist()


def test_placeholder_data_format_config_can_be_read():
    formats = get_data_format_registry()
    assert "example_placeholder_format" in formats["format_id"].tolist()
