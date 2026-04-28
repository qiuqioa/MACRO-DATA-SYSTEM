import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.articles.annotation_store import (
    add_annotation,
    delete_annotation,
    load_annotations,
    save_annotations,
)


def test_add_and_load_annotation(tmp_path):
    annotation = add_annotation(
        "article-1",
        selected_text="sample text",
        note="important note",
        tags=["重点"],
        color="yellow",
        annotation_dir=tmp_path,
    )
    payload = load_annotations("article-1", annotation_dir=tmp_path)
    assert payload["article_id"] == "article-1"
    assert payload["annotations"][0]["annotation_id"] == annotation["annotation_id"]


def test_save_and_load_annotations(tmp_path):
    annotations = [
        {
            "annotation_id": "a1",
            "created_at": "2026-01-01T00:00:00",
            "updated_at": "2026-01-01T00:00:00",
            "selected_text": "x",
            "note": "y",
            "tags": ["待查"],
            "color": "blue",
        }
    ]
    save_annotations("article-2", annotations, annotation_dir=tmp_path)
    payload = load_annotations("article-2", annotation_dir=tmp_path)
    assert payload["annotations"][0]["note"] == "y"


def test_delete_annotation(tmp_path):
    annotation = add_annotation(
        "article-3",
        selected_text="sample text",
        note="to delete",
        annotation_dir=tmp_path,
    )
    deleted = delete_annotation("article-3", annotation["annotation_id"], annotation_dir=tmp_path)
    payload = load_annotations("article-3", annotation_dir=tmp_path)
    assert deleted is True
    assert payload["annotations"] == []
