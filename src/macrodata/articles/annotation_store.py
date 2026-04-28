from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from macrodata.utils import paths as macro_paths


ANNOTATIONS_DIR = getattr(macro_paths, "ANNOTATIONS_DIR", macro_paths.PROJECT_ROOT / "content" / "annotations")


def get_annotation_path(article_id: str, annotation_dir: str | Path | None = None) -> Path:
    base_dir = Path(annotation_dir) if annotation_dir is not None else ANNOTATIONS_DIR
    base_dir.mkdir(parents=True, exist_ok=True)
    return base_dir / f"{article_id}.annotations.json"


def load_annotations(article_id: str, annotation_dir: str | Path | None = None) -> dict[str, Any]:
    path = get_annotation_path(article_id, annotation_dir=annotation_dir)
    if not path.exists():
        return {"article_id": article_id, "annotations": []}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {
        "article_id": data.get("article_id", article_id),
        "annotations": data.get("annotations", []),
    }


def save_annotations(article_id: str, annotations: list[dict[str, Any]], annotation_dir: str | Path | None = None) -> Path:
    path = get_annotation_path(article_id, annotation_dir=annotation_dir)
    payload = {"article_id": article_id, "annotations": annotations}
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def add_annotation(
    article_id: str,
    selected_text: str,
    note: str,
    tags: list[str] | None = None,
    color: str | None = None,
    annotation_dir: str | Path | None = None,
) -> dict[str, Any]:
    payload = load_annotations(article_id, annotation_dir=annotation_dir)
    now = datetime.now().isoformat(timespec="seconds")
    annotation = {
        "annotation_id": uuid.uuid4().hex,
        "created_at": now,
        "updated_at": now,
        "selected_text": selected_text.strip(),
        "note": note.strip(),
        "tags": [tag.strip() for tag in (tags or []) if tag.strip()],
        "color": color or "yellow",
    }
    payload["annotations"].append(annotation)
    save_annotations(article_id, payload["annotations"], annotation_dir=annotation_dir)
    return annotation


def delete_annotation(article_id: str, annotation_id: str, annotation_dir: str | Path | None = None) -> bool:
    payload = load_annotations(article_id, annotation_dir=annotation_dir)
    original_count = len(payload["annotations"])
    remaining = [item for item in payload["annotations"] if item.get("annotation_id") != annotation_id]
    save_annotations(article_id, remaining, annotation_dir=annotation_dir)
    return len(remaining) < original_count


def annotations_to_dataframe(article_id: str, annotation_dir: str | Path | None = None) -> pd.DataFrame:
    payload = load_annotations(article_id, annotation_dir=annotation_dir)
    rows = []
    for item in payload["annotations"]:
        rows.append(
            {
                "article_id": article_id,
                "annotation_id": item.get("annotation_id", ""),
                "created_at": item.get("created_at", ""),
                "updated_at": item.get("updated_at", ""),
                "selected_text": item.get("selected_text", ""),
                "note": item.get("note", ""),
                "tags": ";".join(item.get("tags", [])),
                "color": item.get("color", ""),
            }
        )
    return pd.DataFrame(rows)


def load_all_annotations(annotation_dir: str | Path | None = None) -> pd.DataFrame:
    base_dir = Path(annotation_dir) if annotation_dir is not None else ANNOTATIONS_DIR
    if not base_dir.exists():
        return pd.DataFrame(columns=["article_id", "annotation_id", "created_at", "updated_at", "selected_text", "note", "tags", "color"])

    frames = []
    for path in sorted(base_dir.glob("*.annotations.json")):
        article_id = path.name.replace(".annotations.json", "")
        frame = annotations_to_dataframe(article_id, annotation_dir=base_dir)
        if not frame.empty:
            frames.append(frame)

    if not frames:
        return pd.DataFrame(columns=["article_id", "annotation_id", "created_at", "updated_at", "selected_text", "note", "tags", "color"])
    return pd.concat(frames, ignore_index=True)
