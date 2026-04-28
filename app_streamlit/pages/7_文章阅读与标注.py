import sys
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.articles.annotation_store import (
    add_annotation,
    annotations_to_dataframe,
    delete_annotation,
    load_all_annotations,
    load_annotations,
)
from macrodata.articles.article_loader import (
    article_index_to_dataframe,
    build_article_index,
    load_article,
)
from macrodata.articles.markdown_utils import extract_headings
from macrodata.utils import paths as macro_paths


ARTICLES_DIR = getattr(macro_paths, "ARTICLES_DIR", PROJECT_ROOT / "content" / "articles")


st.set_page_config(page_title="文章阅读与标注", layout="wide")
st.title("文章阅读与标注")

article_index = build_article_index(ARTICLES_DIR)
article_df = article_index_to_dataframe(article_index)

st.header("1. 文章库")
if article_df.empty:
    st.info("当前没有发现 Markdown 文章。你可以先运行 add_article.py 或在 content/articles/ 中放入 .md 文件。")
    st.stop()

all_tags = sorted({tag for tags in article_df["tags"] for tag in (tags or [])})
all_chapters = sorted({chapter for chapter in article_df["chapter_id"] if chapter})

filter_col1, filter_col2, filter_col3 = st.columns(3)
title_keyword = filter_col1.text_input("按标题搜索")
selected_tags = filter_col2.multiselect("按标签筛选", options=all_tags)
selected_chapters = filter_col3.multiselect("按章节筛选", options=all_chapters)

filtered_df = article_df.copy()
if title_keyword:
    filtered_df = filtered_df[filtered_df["title"].str.contains(title_keyword, case=False, na=False)]
if selected_tags:
    filtered_df = filtered_df[filtered_df["tags"].apply(lambda tags: bool(set(tags or []).intersection(selected_tags)))]
if selected_chapters:
    filtered_df = filtered_df[filtered_df["chapter_id"].isin(selected_chapters)]

display_df = filtered_df.copy()
display_df["tags"] = display_df["tags"].apply(lambda tags: ", ".join(tags or []))
st.dataframe(display_df[["title", "date", "tags", "chapter_id", "word_count", "updated_time"]], use_container_width=True)

if filtered_df.empty:
    st.warning("当前筛选条件下没有文章。")
    st.stop()

article_options = {
    f"{row['title']} | {row['date'] or '无日期'}": row for _, row in filtered_df.iterrows()
}
selected_article_label = st.selectbox("选择文章", options=list(article_options.keys()))
selected_article = article_options[selected_article_label]
article_path = PROJECT_ROOT / selected_article["path"]
article = load_article(article_path)

left_col, right_col = st.columns([2, 1])

with right_col:
    st.subheader("文章元数据")
    st.write(f"标题：{article['title']}")
    st.write(f"日期：{article['date'] or '未填写'}")
    st.write(f"章节：{article['chapter_id'] or '未填写'}")
    st.write(f"来源：{article['source']}")
    st.write(f"路径：{article['path']}")
    st.write(f"字数：{article['word_count']}")
    st.write(f"预计阅读时间：{article['reading_time_minutes']} 分钟")
    st.write(f"标签：{', '.join(article['tags']) if article['tags'] else '无'}")

    st.subheader("文章目录")
    headings = extract_headings(article["raw_markdown"])
    if headings:
        for heading in headings:
            indent = "  " * max(int(heading["level"]) - 1, 0)
            st.write(f"{indent}- {heading['text']}")
    else:
        st.caption("未提取到标题层级。")

with left_col:
    st.subheader("文章正文")
    st.markdown(article["content"])

st.header("2. 新增标注")
with st.form("add_annotation_form"):
    selected_text = st.text_area("选中文本（手动粘贴）", height=120)
    note = st.text_area("标注内容", height=120)
    tags_text = st.text_input("标签（用逗号分隔）")
    color = st.selectbox("颜色", options=["yellow", "blue", "green", "red", "gray"], index=0)
    submitted = st.form_submit_button("保存标注")

    if submitted:
        if not selected_text.strip() and not note.strip():
            st.warning("请至少填写选中文本或标注内容。")
        else:
            add_annotation(
                article["article_id"],
                selected_text=selected_text,
                note=note,
                tags=[item.strip() for item in tags_text.split(",") if item.strip()],
                color=color,
            )
            st.success("标注已保存。")
            st.rerun()

st.header("3. 已有标注")
annotation_payload = load_annotations(article["article_id"])
annotation_items = annotation_payload.get("annotations", [])
if not annotation_items:
    st.info("当前文章还没有标注。")
else:
    for item in annotation_items:
        with st.container():
            st.markdown(f"**颜色**：`{item.get('color', '')}`")
            st.markdown(f"**选中文本**：{item.get('selected_text', '')}")
            st.markdown(f"**标注内容**：{item.get('note', '')}")
            st.markdown(f"**标签**：{', '.join(item.get('tags', [])) or '无'}")
            st.caption(f"创建时间：{item.get('created_at', '')} | 更新时间：{item.get('updated_at', '')}")
            if st.button("删除该标注", key=f"delete_annotation_{item.get('annotation_id')}"):
                delete_annotation(article["article_id"], item.get("annotation_id", ""))
                st.success("标注已删除。")
                st.rerun()
            st.divider()

st.header("4. 导出")
article_annotations_df = annotations_to_dataframe(article["article_id"])
article_csv = article_annotations_df.to_csv(index=False, encoding="utf-8-sig")
st.download_button(
    "导出当前文章标注 CSV",
    data=article_csv,
    file_name=f"{article['article_id']}_annotations.csv",
    mime="text/csv",
)

all_annotations_df = load_all_annotations()
all_annotations_csv = all_annotations_df.to_csv(index=False, encoding="utf-8-sig")
st.download_button(
    "导出全部标注索引 CSV",
    data=all_annotations_csv,
    file_name="all_annotations_index.csv",
    mime="text/csv",
)
