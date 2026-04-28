import sys
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.news.news_sources import (
    get_enabled_sources,
    load_news_sources,
    news_sources_to_dataframe,
    validate_news_sources,
)
from macrodata.news.news_store import get_news_store_path, load_news_items, news_items_to_dataframe, append_news_items
from macrodata.news.rss_fetcher import fetch_all_enabled_rss_sources


st.set_page_config(page_title="经济资讯中心", layout="wide")
st.title("经济资讯中心")

sources_config = load_news_sources()
validation = validate_news_sources(sources_config)
sources_df = news_sources_to_dataframe(sources_config)
enabled_sources = get_enabled_sources(sources_config)

st.header("1. 资讯源配置")
if not sources_df.empty:
    st.dataframe(sources_df, use_container_width=True)
else:
    st.info("当前没有资讯源配置。")

if validation["errors"]:
    for error in validation["errors"]:
        st.error(error)
if validation["warnings"]:
    for warning in validation["warnings"]:
        st.warning(warning)

st.subheader("当前启用源")
if enabled_sources:
    st.dataframe(pd.DataFrame(enabled_sources), use_container_width=True)
else:
    st.info("当前没有启用的资讯源。可以先在 content/news/news_sources.yaml 中补充并启用 RSS 源。")

st.header("2. 抓取资讯")
if st.button("抓取资讯"):
    fetched_items = fetch_all_enabled_rss_sources()
    if not fetched_items:
        st.info("当前没有可抓取的 enabled RSS 源，或本次未抓到公开资讯。")
    else:
        combined_items = append_news_items(fetched_items)
        st.success(f"本次抓取 {len(fetched_items)} 条，当前本地资讯库共 {len(combined_items)} 条。")

news_store_exists = get_news_store_path().exists()
news_items = load_news_items()
news_df = news_items_to_dataframe(news_items)

st.header("3. 资讯列表")
if news_df.empty:
    st.info("当前没有资讯数据。")
    st.stop()

if not news_store_exists:
    st.info("当前未发现本地抓取结果文件，页面正在使用 sample 资讯数据。")

news_df["published_dt"] = pd.to_datetime(news_df["published_at"], errors="coerce")

filter_col1, filter_col2, filter_col3 = st.columns(3)
filter_col4, filter_col5, filter_col6 = st.columns(3)

sources = sorted([item for item in news_df["source_name"].dropna().unique().tolist() if item])
categories = sorted([item for item in news_df["macro_category"].dropna().unique().tolist() if item])
regions = sorted([item for item in news_df["country_or_region"].dropna().unique().tolist() if item])
languages = sorted([item for item in news_df["language"].dropna().unique().tolist() if item])
importance_levels = sorted([item for item in news_df["importance"].dropna().unique().tolist() if item])

selected_sources = filter_col1.multiselect("来源", options=sources)
selected_categories = filter_col2.multiselect("宏观分类", options=categories)
selected_regions = filter_col3.multiselect("国家/地区", options=regions)
selected_languages = filter_col4.multiselect("语言", options=languages)
selected_importance = filter_col5.multiselect("重要性", options=importance_levels)
keyword = filter_col6.text_input("关键词")

filtered_df = news_df.copy()
if selected_sources:
    filtered_df = filtered_df[filtered_df["source_name"].isin(selected_sources)]
if selected_categories:
    filtered_df = filtered_df[filtered_df["macro_category"].isin(selected_categories)]
if selected_regions:
    filtered_df = filtered_df[filtered_df["country_or_region"].isin(selected_regions)]
if selected_languages:
    filtered_df = filtered_df[filtered_df["language"].isin(selected_languages)]
if selected_importance:
    filtered_df = filtered_df[filtered_df["importance"].isin(selected_importance)]
if keyword:
    keyword_mask = (
        filtered_df["title"].fillna("").str.contains(keyword, case=False)
        | filtered_df["summary"].fillna("").str.contains(keyword, case=False)
        | filtered_df["raw_excerpt"].fillna("").str.contains(keyword, case=False)
    )
    filtered_df = filtered_df[keyword_mask]

valid_dates = filtered_df["published_dt"].dropna()
if not valid_dates.empty:
    date_col1, date_col2 = st.columns(2)
    start_date = date_col1.date_input("开始日期", value=valid_dates.min().date())
    end_date = date_col2.date_input("结束日期", value=valid_dates.max().date())
    filtered_df = filtered_df[
        (filtered_df["published_dt"].isna())
        | (
            (filtered_df["published_dt"].dt.date >= start_date)
            & (filtered_df["published_dt"].dt.date <= end_date)
        )
    ]

export_df = filtered_df.drop(columns=["published_dt"], errors="ignore").copy()
export_csv = export_df.to_csv(index=False, encoding="utf-8-sig")
st.download_button(
    "导出当前筛选结果 CSV",
    data=export_csv,
    file_name="filtered_news_items.csv",
    mime="text/csv",
)

filtered_df = filtered_df.sort_values(by=["published_dt", "published_at"], ascending=[False, False], na_position="last")
st.caption(f"当前筛选结果：{len(filtered_df)} 条")

if filtered_df.empty:
    st.warning("当前筛选条件下没有资讯。")
    st.stop()

for _, row in filtered_df.iterrows():
    with st.container():
        st.markdown(f"### {row['title']}")
        st.caption(
            f"来源：{row['source_name']} | 时间：{row['published_at'] or '未知'} | "
            f"分类：{row['macro_category']} | 地区：{row['country_or_region']} | "
            f"语言：{row['language']} | 重要性：{row['importance']}"
        )
        st.write(row["summary"])
        st.write(f"标签：{row['tags'] or '无'}")
        if row["url"]:
            st.markdown(f"[原文链接]({row['url']})")
        st.divider()
