import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.core.registry import get_source_registry


st.set_page_config(page_title="数据源目录", layout="wide")
st.title("数据源目录")

sources = get_source_registry()

if sources.empty:
    st.info("当前没有数据源配置。")
else:
    st.dataframe(sources, use_container_width=True)
    st.download_button(
        "下载当前数据源目录 CSV",
        sources.to_csv(index=False).encode("utf-8-sig"),
        file_name="source_registry.csv",
        mime="text/csv",
    )
