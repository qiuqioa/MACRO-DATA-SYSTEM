import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.news.news_sources import get_enabled_sources, load_news_sources
from macrodata.news.news_store import append_news_items, get_news_store_path
from macrodata.news.rss_fetcher import fetch_all_enabled_rss_sources


def main() -> int:
    config = load_news_sources()
    enabled_sources = get_enabled_sources(config)
    if not enabled_sources:
        print("No enabled news sources found. Nothing to fetch.")
        return 0

    fetched_items = fetch_all_enabled_rss_sources()
    if not fetched_items:
        print("No public RSS items were fetched from enabled sources.")
        return 0

    combined_items = append_news_items(fetched_items, store_path=get_news_store_path())
    print(f"Enabled sources: {len(enabled_sources)}")
    print(f"Fetched items this run: {len(fetched_items)}")
    print(f"Stored items after deduplication: {len(combined_items)}")
    print(f"News store path: {get_news_store_path()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
