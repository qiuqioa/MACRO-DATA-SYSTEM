import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.core.registry import get_chapter_note_path, get_chapter_registry


st.set_page_config(page_title="章节学习笔记", layout="wide")
st.title("章节学习笔记")

chapters = get_chapter_registry()
st.dataframe(chapters, use_container_width=True)

if chapters.empty:
    st.warning("尚未配置章节。")
    st.stop()

chapter_options = chapters["chapter_id"].tolist()
selected_chapter = st.selectbox("选择章节", chapter_options)
note_path = get_chapter_note_path(selected_chapter)

if note_path and note_path.exists():
    st.markdown(note_path.read_text(encoding="utf-8"))
else:
    st.warning("未找到该章节的 Markdown 笔记。")
