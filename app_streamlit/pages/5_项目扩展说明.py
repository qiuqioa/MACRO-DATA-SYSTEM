import streamlit as st


st.set_page_config(page_title="项目扩展说明", layout="wide")
st.title("项目扩展说明")

st.subheader("新增一章")
st.code('python scripts/generate_new_chapter.py --chapter_id chapter_02 --title "待补充"', language="bash")
st.write("脚本会生成章节笔记、指标配置和数据格式配置占位文件。随后手动更新 config/chapters.yaml。")

st.subheader("新增指标")
st.write("编辑 config/indicators/ 下对应章节 YAML，字段结构参考 config/indicators/indicator_schema.yaml。")

st.subheader("新增数据源")
st.write("编辑 config/sources.yaml，增加 source_id、机构、网站、下载方式、格式和注意事项。")

st.subheader("新增数据格式")
st.write("编辑 config/data_formats/ 下对应章节 YAML，记录文件类型、编码、表头、时间列、数值列、维度列和缺失值规则。")

st.subheader("后续开发爬虫和可视化")
st.write("真实数据抓取从 src/macrodata/ingest/ 扩展，清洗转换从 src/macrodata/transform/ 扩展，入库和查询从 src/macrodata/warehouse/ 扩展。")
