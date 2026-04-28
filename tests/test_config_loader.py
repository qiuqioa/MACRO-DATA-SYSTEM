import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.core.config_loader import load_chapters_config, load_sources_config, load_yaml


def test_load_yaml_reads_yaml_file():
    data = load_yaml("config/project.yaml")
    assert "project" in data


def test_chapters_yaml_can_be_loaded():
    data = load_chapters_config()
    assert "chapters" in data
    assert data["chapters"][0]["chapter_id"] == "chapter_01"


def test_sources_yaml_can_be_loaded():
    data = load_sources_config()
    assert "sources" in data
    assert data["sources"][0]["source_id"] == "placeholder_source"
