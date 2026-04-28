import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.core.registry import get_data_format_registry


st.set_page_config(page_title="数据格式说明", layout="wide")
st.title("数据格式说明")

formats = get_data_format_registry()

if formats.empty:
    st.info("当前没有数据格式说明。")
else:
    st.info("当前展示的是数据格式配置骨架，后续可逐章补充真实文件结构。")
    st.dataframe(formats, use_container_width=True)
