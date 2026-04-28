from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def plot_time_series(df: pd.DataFrame, time_col: str, columns: list[str]):
    melted = df.loc[:, [time_col, *columns]].melt(id_vars=time_col, value_vars=columns, var_name="series", value_name="value")
    fig = px.line(melted, x=time_col, y="value", color="series", title="时间序列对比")
    fig.update_layout(xaxis_title=time_col, yaxis_title="value")
    return fig


def plot_scatter_with_fit(df: pd.DataFrame, x_col: str, y_col: str, fitted_col: str | None = None):
    fig = px.scatter(df, x=x_col, y=y_col, title=f"{y_col} 与 {x_col} 散点图")
    if fitted_col and fitted_col in df.columns:
        sorted_df = df.sort_values(x_col)
        fig.add_trace(
            go.Scatter(
                x=sorted_df[x_col],
                y=sorted_df[fitted_col],
                mode="lines",
                name=fitted_col,
            )
        )
    fig.update_layout(xaxis_title=x_col, yaxis_title=y_col)
    return fig


def plot_residuals(df: pd.DataFrame, time_col: str, residual_col: str):
    fig = px.line(df, x=time_col, y=residual_col, title="残差时序图")
    fig.add_hline(y=0.0, line_dash="dash")
    fig.update_layout(xaxis_title=time_col, yaxis_title=residual_col)
    return fig


def plot_correlation_heatmap(corr_df: pd.DataFrame):
    fig = go.Figure(
        data=go.Heatmap(
            z=corr_df.values,
            x=corr_df.columns.tolist(),
            y=corr_df.index.tolist(),
            colorscale="RdBu",
            zmid=0,
        )
    )
    fig.update_layout(title="相关系数矩阵", xaxis_title="变量", yaxis_title="变量")
    return fig
