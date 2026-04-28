# 宏观经济数据分析学习系统

本项目用于支持《宏观经济数据分析手册》的学习、配置整理、静态展示和本地交互分析。项目坚持配置驱动、本地优先、低成本维护的原则。

当前已经包含：

- 基础框架与配置目录
- Streamlit 本地应用
- 回归实验室
- 文章阅读与标注
- 经济资讯摘要系统
- GitHub Pages 静态展示版

## 安装依赖

```bash
pip install -r requirements.txt
```

## 启动 Streamlit 本地版

```bash
streamlit run app_streamlit/app.py
```

Streamlit 本地版负责：

- 回归实验室
- 文章标注
- 本地交互分析
- 配置浏览与实验功能

## 第五阶段：GitHub Pages 静态展示版

第五阶段新增了 `site/` 子项目，用于生成纯静态网站并部署到 GitHub Pages。

### 静态展示版用途

- 展示项目首页
- 展示章节目录
- 展示指标目录
- 展示数据源目录
- 展示数据格式说明
- 展示公开文章列表
- 展示资讯摘要列表
- 展示轻量静态图表预留区

### 与 Streamlit 本地版区别

- Streamlit 本地版：面向交互分析、本地实验和个人工作流
- GitHub Pages 静态版：面向公开展示和只读访问

静态版不会替代本地版。

### 如何导出静态数据

在项目根目录运行：

```bash
python scripts/export_static_site_data.py
```

该脚本会从现有 YAML、Markdown 和 CSV 中导出轻量 JSON 到：

- `site/public/data/`

### 如何本地预览 site

```bash
python scripts/export_static_site_data.py
cd site
npm install
npm run dev
```

### 如何构建静态网站

```bash
cd site
npm run build
```

构建输出目录为：

- `site/dist/`

### 如何部署到 GitHub Pages

仓库已提供 GitHub Actions 工作流：

- `.github/workflows/deploy_pages.yml`

使用方式：

1. 将项目推送到 GitHub 仓库
2. 在 `Settings > Pages` 中选择通过 GitHub Actions 部署
3. 推送到 `main` 或 `master` 分支后，工作流会自动：
   - 安装 Python 依赖
   - 导出静态 JSON
   - 安装前端依赖
   - 构建 `site/`
   - 部署 `site/dist`

不需要额外提供 token，默认 `GITHUB_TOKEN` 即可。

### 不应发布哪些数据

静态展示版不会导出以下内容：

- `data/raw/`
- `data/interim/`
- `data/processed/`
- `data/warehouse/`
- `content/annotations/`
- `.env`
- token 或其他凭证
- 本地绝对路径
- 未标记 `public: true` 的文章全文
- 商业媒体全文

### 如何保护私人文章和标注

- 私人标注不会被静态导出
- 文章即使被导出到 `articles.json`，默认也只导出元数据和摘要
- 未标记 `public: true` 的文章不会导出全文

### 如何更新网站

每次你更新了配置、公开文章或资讯摘要后，重新运行：

```bash
python scripts/export_static_site_data.py
```

如果要重新生成站点构建结果，再执行：

```bash
cd site
npm run build
```

## 文章与资讯系统

### 添加 Markdown 文章

```bash
python scripts/add_article.py --title "我的GDP学习笔记" --chapter_id chapter_01 --tags GDP 宏观经济
```

文章目录：

- `content/articles/`

### 校验资讯源

```bash
python scripts/validate_news_sources.py
```

### 抓取公开 RSS 资讯

```bash
python scripts/fetch_news.py
```

如果当前没有启用的 RSS 源，脚本会提示但不会报错。

## 回归实验室

Streamlit 本地版支持：

- 多级数据回退读取
- 常用变量变换
- OLS 回归
- 描述统计与诊断
- 图形展示

## 自动化测试

```bash
pytest
```

## Git 与内容说明

- `content/news/news_items.csv` 默认不提交
- `content/news/news_items_sample.csv` 保留在仓库中
- `site/node_modules/` 与 `site/dist/` 已忽略
- `site/public/data/*.json` 默认可提交，便于 GitHub Pages 展示
