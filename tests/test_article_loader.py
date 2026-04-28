import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.articles.article_loader import (
    article_to_metadata,
    build_article_index,
    parse_front_matter,
    scan_articles,
)


def test_scan_articles_finds_markdown_files(tmp_path):
    article_path = tmp_path / "sample.md"
    article_path.write_text("# Title\n\nBody", encoding="utf-8")
    files = scan_articles(tmp_path)
    assert article_path in files


def test_parse_front_matter_returns_metadata_and_body():
    text = "---\ntitle: Test Article\ntags:\n  - 宏观\n---\n\n# Heading\nBody"
    metadata, body = parse_front_matter(text)
    assert metadata["title"] == "Test Article"
    assert metadata["tags"] == ["宏观"]
    assert body.startswith("# Heading")


def test_build_article_index_generates_metadata(tmp_path):
    article_path = tmp_path / "sample_article.md"
    article_path.write_text(
        "---\ntitle: Index Test\ndate: 2026-01-01\ntags: [测试]\nchapter_id: chapter_01\nsource: personal\n---\n\n正文内容",
        encoding="utf-8",
    )
    index = build_article_index(tmp_path)
    metadata = article_to_metadata(article_path)
    assert len(index) == 1
    assert index[0]["title"] == "Index Test"
    assert metadata["chapter_id"] == "chapter_01"
