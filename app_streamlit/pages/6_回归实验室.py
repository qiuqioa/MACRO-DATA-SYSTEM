import sys
import warnings
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.analysis.dataset_builder import (
    build_regression_dataset,
    discover_available_datasets,
    infer_numeric_columns,
    infer_time_column,
    load_dataset,
)
from macrodata.analysis.diagnostics import (
    calculate_basic_stats,
    calculate_correlation_matrix,
    calculate_vif,
    check_time_series_warning,
)
from macrodata.analysis.plotting import (
    plot_correlation_heatmap,
    plot_residuals,
    plot_scatter_with_fit,
    plot_time_series,
)
from macrodata.analysis.regression import (
    add_fitted_and_residuals,
    export_regression_result,
    make_regression_summary_dict,
    regression_result_to_dataframe,
    run_ols,
)
from macrodata.analysis.transformations import apply_transformation
from macrodata.core.config_loader import load_yaml
from macrodata.utils.dataframe_utils import parse_time_series


st.set_page_config(page_title="回归实验室", layout="wide")
st.title("回归实验室")

lab_config = load_yaml(PROJECT_ROOT / "config" / "analysis" / "regression_lab.yaml")
allowed_transformations = lab_config.get(
    "allowed_transformations",
    ["level", "log", "diff", "log_diff", "pct_change", "yoy", "qoq", "zscore"],
)
allowed_standard_errors = lab_config.get("allowed_standard_errors", ["ordinary", "HC1", "HC3", "HAC"])
default_hac_lags = int(lab_config.get("default_hac_lags", 2))
output_dir = PROJECT_ROOT / lab_config.get("output_dir", "outputs/regression")
warning_texts = lab_config.get("warning_texts", [])


@st.cache_data(show_spinner=False)
def get_dataset_catalog():
    return discover_available_datasets()


@st.cache_data(show_spinner=False)
def get_dataset(dataset_id: str) -> pd.DataFrame:
    return load_dataset(dataset_id)


datasets = get_dataset_catalog()
dataset_map = {item["label"]: item for item in datasets}

st.header("1. 数据集选择")
selected_label = st.selectbox("选择数据集", options=list(dataset_map.keys()))
selected_dataset = dataset_map[selected_label]
df = get_dataset(selected_dataset["dataset_id"])
dataset_meta = df.attrs.get("dataset_meta", selected_dataset)

if dataset_meta.get("is_sample_data"):
    st.info("当前没有发现可直接用于回归实验室的真实宏观数据，页面正在使用模拟示例数据。")
else:
    st.success("已加载可用数据集。")

st.caption("说明：示例数据为模拟数据，仅用于测试回归实验室功能。")
st.dataframe(df.head(20), use_container_width=True)

st.header("2. 时间列与样本区间")
inferred_time_col = infer_time_column(df)
time_options = ["不使用时间列", *df.columns.tolist()]
default_time_index = time_options.index(inferred_time_col) if inferred_time_col in time_options else 0
time_col_selection = st.selectbox("时间列", options=time_options, index=default_time_index)
time_col = None if time_col_selection == "不使用时间列" else time_col_selection

start_value = None
end_value = None
if time_col:
    parsed_time = parse_time_series(df[time_col])
    if parsed_time.notna().any():
        min_date = parsed_time.min().date()
        max_date = parsed_time.max().date()
        start_col, end_col = st.columns(2)
        start_value = start_col.date_input("样本起点", value=min_date, min_value=min_date, max_value=max_date)
        end_value = end_col.date_input("样本终点", value=max_date, min_value=min_date, max_value=max_date)
    else:
        st.warning("当前所选时间列无法稳定解析为日期，样本区间筛选已跳过。")
        time_col = None

numeric_columns = infer_numeric_columns(df)

st.header("3. 变量选择")
if len(numeric_columns) < 2:
    st.error("当前数据集中可用于回归的数值变量不足两个。")
    st.stop()

y_col = st.selectbox("Y 变量", options=numeric_columns, index=0)
x_candidates = [column for column in numeric_columns if column != y_col]
x_cols = st.multiselect("X 变量", options=x_candidates, default=x_candidates[: min(2, len(x_candidates))])

if not x_cols:
    st.warning("请至少选择一个 X 变量。")
    st.stop()

stats_df = calculate_basic_stats(df, [y_col, *x_cols])
st.dataframe(stats_df, use_container_width=True)

st.header("4. 变量变换")
transformation_records = []
transformed_df = df.copy()
transformation_warnings: list[str] = []

variables = [("Y", y_col), *[(f"X{i + 1}", column) for i, column in enumerate(x_cols)]]
for role, column in variables:
    with st.expander(f"{role} 变量设置: {column}", expanded=(role == "Y")):
        transform_method = st.selectbox(
            f"{column} 变换方式",
            options=allowed_transformations,
            key=f"transform_method_{column}",
        )
        default_periods = 12 if transform_method == "yoy" else 1
        periods = st.number_input(
            f"{column} periods",
            min_value=1,
            value=default_periods,
            step=1,
            key=f"transform_periods_{column}",
        )
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            transformed_series = apply_transformation(
                transformed_df,
                column=column,
                method=transform_method,
                periods=int(periods),
            )
        for warning in caught:
            transformation_warnings.append(f"{column}: {warning.message}")
        transformed_df[transformed_series.name] = transformed_series
        transformation_records.append(
            {
                "original_column": column,
                "transformed_column": transformed_series.name,
                "method": transform_method,
                "periods": int(periods),
            }
        )

if transformation_warnings:
    for message in transformation_warnings:
        st.warning(message)

transformation_map = {item["original_column"]: item["transformed_column"] for item in transformation_records}
transformed_columns_to_show = [column for column in [time_col, *transformation_map.values()] if column]
st.dataframe(transformed_df.loc[:, transformed_columns_to_show].head(20), use_container_width=True)

regression_bundle = build_regression_dataset(
    transformed_df,
    y_col=transformation_map[y_col],
    x_cols=[transformation_map[column] for column in x_cols],
    time_col=time_col,
    start=start_value,
    end=end_value,
)

prepared_df = regression_bundle["prepared_data"]
regression_df = regression_bundle["data"]
transformed_y_col = transformation_map[y_col]
transformed_x_cols = [transformation_map[column] for column in x_cols]

st.caption(
    f"原始样本量: {regression_bundle['original_n']} | "
    f"区间对齐后样本量: {regression_bundle['aligned_n']} | "
    f"回归有效样本量: {regression_bundle['regression_n']}"
)

st.header("5. 图形探索")
if time_col and not prepared_df.empty:
    st.plotly_chart(
        plot_time_series(prepared_df, time_col=time_col, columns=[transformed_y_col, *transformed_x_cols]),
        use_container_width=True,
    )
else:
    st.info("未使用时间列，已跳过时间序列图。")

scatter_x = st.selectbox("散点图 X 变量", options=transformed_x_cols)
scatter_df = prepared_df.dropna(subset=[transformed_y_col, scatter_x])
st.plotly_chart(
    plot_scatter_with_fit(scatter_df, x_col=scatter_x, y_col=transformed_y_col),
    use_container_width=True,
)

corr_df = calculate_correlation_matrix(prepared_df, [transformed_y_col, *transformed_x_cols])
st.plotly_chart(plot_correlation_heatmap(corr_df), use_container_width=True)

st.header("6. 回归设定")
add_constant = st.checkbox("加入常数项", value=True)
standard_error_label_map = {
    "ordinary": "普通",
    "HC1": "HC1",
    "HC3": "HC3",
    "HAC": "HAC",
}
selected_standard_error = st.selectbox(
    "标准误类型",
    options=allowed_standard_errors,
    format_func=lambda item: standard_error_label_map.get(item, item),
)
hac_lags = None
if selected_standard_error == "HAC":
    hac_lags = st.number_input("HAC maxlags", min_value=1, value=default_hac_lags, step=1)

if regression_df.empty or len(regression_df) <= len(transformed_x_cols):
    st.error("当前回归有效样本不足，请调整变量、变换或样本区间。")
    st.stop()

result = run_ols(
    regression_df,
    y_col=transformed_y_col,
    x_cols=transformed_x_cols,
    add_constant=add_constant,
    robust_se=None if selected_standard_error == "ordinary" else selected_standard_error,
    hac_maxlags=int(hac_lags) if hac_lags is not None else None,
)
coefficients_df = regression_result_to_dataframe(result)
summary_dict = make_regression_summary_dict(result)
result_df = add_fitted_and_residuals(regression_df, result, transformed_y_col, transformed_x_cols)

st.header("7. 回归结果")
st.code(summary_dict["equation_string"])
metrics_col1, metrics_col2, metrics_col3, metrics_col4, metrics_col5 = st.columns(5)
metrics_col1.metric("R²", f"{summary_dict['r_squared']:.4f}")
metrics_col2.metric("调整后 R²", f"{summary_dict['adj_r_squared']:.4f}")
metrics_col3.metric("样本量", str(summary_dict["nobs"]))
metrics_col4.metric("AIC", f"{summary_dict['aic']:.2f}")
metrics_col5.metric("BIC", f"{summary_dict['bic']:.2f}")

st.dataframe(coefficients_df, use_container_width=True)
st.subheader("拟合值与残差")
st.dataframe(result_df, use_container_width=True)

if time_col and time_col in result_df.columns:
    st.plotly_chart(plot_residuals(result_df, time_col=time_col, residual_col="residual"), use_container_width=True)

st.subheader("多重共线性参考")
st.dataframe(calculate_vif(regression_df, transformed_x_cols), use_container_width=True)

download_csv = coefficients_df.to_csv(index=False, encoding="utf-8-sig")
st.download_button(
    "下载系数表 CSV",
    data=download_csv,
    file_name="regression_coefficients.csv",
    mime="text/csv",
)

if st.button("导出结果到 outputs/regression"):
    exported = export_regression_result(result, output_dir=output_dir, prefix="regression_lab")
    st.success(f"已导出结果：{exported['coefficients_csv']} 和 {exported['summary_csv']}")

st.header("8. 方法提醒")
for text in warning_texts:
    st.write(f"- {text}")

for text in check_time_series_warning(regression_df, transformed_y_col, transformed_x_cols):
    st.write(f"- {text}")

st.info(
    "本页面用于宏观数据探索性回归。宏观时间序列常存在趋势、季节性、自相关和伪回归问题。"
    "正式论文或研究中，应进一步进行平稳性检验、协整检验、滞后结构选择和稳健性检验。"
)
