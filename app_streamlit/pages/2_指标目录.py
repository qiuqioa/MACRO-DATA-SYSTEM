import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.core.registry import get_indicator_registry


st.set_page_config(page_title="指标目录", layout="wide")
st.title("指标目录")

indicators = get_indicator_registry()

if indicators.empty:
    st.info("当前没有真实指标，后续可在 config/indicators/ 中补充。")
else:
    if (indicators.get("status") == "placeholder").all():
        st.info("当前展示的是 placeholder 指标配置，不代表任何真实宏观指标。")
    st.dataframe(indicators, use_container_width=True)
    st.download_button(
        "下载当前指标目录 CSV",
        indicators.to_csv(index=False).encode("utf-8-sig"),
        file_name="indicator_registry.csv",
        mime="text/csv",
    )
