# 数据治理说明

## 原则

1. 原始数据、处理中间数据和数据库文件不上传 GitHub。
2. 指标口径、来源、字段结构和更新规则先登记，再开发采集逻辑。
3. 所有敏感凭证不得写入代码或配置文件。

## 目录

- `data/raw/`: 原始文件。
- `data/interim/`: 中间处理文件。
- `data/processed/`: 清洗后的文件。
- `data/warehouse/`: DuckDB、Parquet 等本地数据仓库文件。
- `data/manual_import/`: 手动下载后待导入的文件。
