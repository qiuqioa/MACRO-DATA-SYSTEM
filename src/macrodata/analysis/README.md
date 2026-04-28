# analysis

该目录用于承载后续宏观数据分析模块。

当前第三阶段已经加入“回归实验室”所需的基础能力：

- `dataset_builder.py`：发现可用数据集、识别时间列、构建回归样本
- `transformations.py`：变量变换
- `regression.py`：通用 OLS 回归与结果导出
- `diagnostics.py`：描述统计、相关性、VIF 与提示信息
- `plotting.py`：适合 Streamlit 展示的 Plotly 图表
