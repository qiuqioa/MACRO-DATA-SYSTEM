import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.core.config_loader import load_project_config


st.set_page_config(page_title="宏观经济数据分析学习系统", layout="wide")

project = load_project_config().get("project", {})

st.title("宏观经济数据分析学习系统")
st.info("当前状态：框架阶段，尚未接入真实数据。")

st.subheader("项目目标")
st.write(
    "本项目用于支持《宏观经济数据分析手册》的逐章学习，并在学习过程中逐步整理章节笔记、"
    "指标目录、数据源说明、数据格式、更新规则，以及后续可扩展的数据抓取、清洗、入库和可视化模块。"
)

st.subheader("当前项目配置")
st.json(project)

st.subheader("后续工作流程")
st.markdown(
    """
1. 逐章阅读书本
2. 提炼章节知识点
3. 整理指标目录
4. 整理数据来源网站
5. 整理数据格式表格
6. 再开发数据抓取与展示功能
"""
)
