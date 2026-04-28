"""News metadata ingestion and presentation helpers."""

from macrodata.news.news_classifier import (
    assign_importance,
    classify_macro_category,
    infer_language,
    tag_news_item,
)
from macrodata.news.news_sources import (
    get_enabled_sources,
    load_news_sources,
    news_sources_to_dataframe,
    validate_news_sources,
)
from macrodata.news.news_store import (
    append_news_items,
    deduplicate_news_items,
    get_news_store_path,
    load_news_items,
    news_items_to_dataframe,
    save_news_items,
)
from macrodata.news.rss_fetcher import (
    fetch_all_enabled_rss_sources,
    fetch_rss_source,
    normalize_news_item,
    parse_rss_entries,
)
from macrodata.news.summarizer_placeholder import summarize_news_placeholder

__all__ = [
    "append_news_items",
    "assign_importance",
    "classify_macro_category",
    "deduplicate_news_items",
    "fetch_all_enabled_rss_sources",
    "fetch_rss_source",
    "get_enabled_sources",
    "get_news_store_path",
    "infer_language",
    "load_news_items",
    "load_news_sources",
    "news_items_to_dataframe",
    "news_sources_to_dataframe",
    "normalize_news_item",
    "parse_rss_entries",
    "save_news_items",
    "summarize_news_placeholder",
    "tag_news_item",
    "validate_news_sources",
]
