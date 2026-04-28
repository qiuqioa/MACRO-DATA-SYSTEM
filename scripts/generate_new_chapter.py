import argparse
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def render_note(chapter_id: str, title: str) -> str:
    chapter_number = chapter_id.replace("chapter_", "").lstrip("0") or "X"
    return f"""# 第 {chapter_number} 章：{title}

## 1. 本章核心问题

待补充。

## 2. 本章知识点提炼

待补充。

## 3. 本章分析框架

待补充。

## 4. 本章涉及的宏观指标

待补充。

## 5. 本章涉及的数据来源

待补充。

## 6. 本章数据格式与字段说明

待补充。

## 7. 本章指标更新规则

待补充。

## 8. 本章可视化与分析需求

待补充。

## 9. 后续待补充问题

待补充。
"""


def render_indicator_config(chapter_id: str) -> str:
    return f"""chapter_id: "{chapter_id}"
status: "placeholder"
notes: "当前不填具体指标，后续由用户根据章节内容补充。"
indicators: []
"""


def render_data_format_config(chapter_id: str) -> str:
    return f"""chapter_id: "{chapter_id}"
status: "placeholder"
notes: "当前不填具体数据格式，后续由用户根据章节数据来源补充。"
data_formats: []
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--chapter_id", required=True)
    parser.add_argument("--title", required=True)
    args = parser.parse_args()

    note_path = PROJECT_ROOT / "notes" / "chapters" / f"{args.chapter_id}_placeholder.md"
    indicator_path = PROJECT_ROOT / "config" / "indicators" / f"{args.chapter_id}_placeholder.yaml"
    data_format_path = PROJECT_ROOT / "config" / "data_formats" / f"{args.chapter_id}_placeholder.yaml"

    for path, content in [
        (note_path, render_note(args.chapter_id, args.title)),
        (indicator_path, render_indicator_config(args.chapter_id)),
        (data_format_path, render_data_format_config(args.chapter_id)),
    ]:
        if path.exists():
            print(f"已存在，跳过：{path}")
            continue
        path.write_text(content, encoding="utf-8")
        print(f"已创建：{path}")

    print("请手动更新 config/chapters.yaml，将新章节加入 chapters 列表。")


if __name__ == "__main__":
    main()
