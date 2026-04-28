import sys
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.news.news_sources import get_enabled_sources, load_news_sources, validate_news_sources


def test_news_sources_yaml_can_be_loaded():
    config = load_news_sources()
    assert "sources" in config
    assert config["sources"][0]["source_id"] == "placeholder_source"


def test_enabled_sources_filtering(tmp_path):
    path = tmp_path / "news_sources.yaml"
    path.write_text(
        yaml.safe_dump(
            {
                "sources": [
                    {
                        "source_id": "enabled_source",
                        "source_name": "Enabled",
                        "source_type": "rss",
                        "institution": "Test",
                        "url": "https://example.com",
                        "rss_url": "https://example.com/rss.xml",
                        "language": "en",
                        "country_or_region": "US",
                        "macro_categories": [],
                        "fetch_method": "rss",
                        "enabled": True,
                        "notes": "",
                    },
                    {
                        "source_id": "disabled_source",
                        "source_name": "Disabled",
                        "source_type": "rss",
                        "institution": "Test",
                        "url": "",
                        "rss_url": "",
                        "language": "zh",
                        "country_or_region": "CN",
                        "macro_categories": [],
                        "fetch_method": "placeholder",
                        "enabled": False,
                        "notes": "",
                    },
                ]
            },
            allow_unicode=True,
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    config = load_news_sources(path)
    enabled = get_enabled_sources(config)
    assert len(enabled) == 1
    assert enabled[0]["source_id"] == "enabled_source"


def test_placeholder_source_does_not_error():
    config = load_news_sources()
    report = validate_news_sources(config)
    assert report["is_valid"] is True
    assert report["errors"] == []
