# site

`site/` 是本项目的 GitHub Pages 静态展示子项目。

## 用途

- 展示项目首页
- 展示章节、指标、数据源、数据格式目录
- 展示公开文章元数据
- 展示资讯摘要
- 展示轻量图表预留区

本子项目不替代本地 Streamlit。交互分析、回归实验室、文章标注仍在本地版中完成。

## 安装依赖

```bash
cd site
npm install
```

## 本地开发

先在项目根目录导出静态数据：

```bash
python scripts/export_static_site_data.py
```

然后启动前端：

```bash
cd site
npm run dev
```

## 构建

```bash
cd site
npm run build
```

## 数据来源

网站从 `public/data/*.json` 读取数据，这些 JSON 由：

- `python scripts/export_static_site_data.py`

生成。源数据来自项目现有的 YAML、Markdown 和 CSV。

## 部署到 GitHub Pages

仓库已提供：

- `.github/workflows/deploy_pages.yml`

你需要在 GitHub 仓库 `Settings > Pages` 中选择通过 GitHub Actions 部署。

## 常见问题

1. 页面空白：
   先确认已经运行 `python scripts/export_static_site_data.py`。
2. GitHub Pages 路径不对：
   `vite.config.ts` 会尝试根据 `GITHUB_REPOSITORY` 自动设置 `base`。
3. 为什么没有全文文章或私人标注：
   静态站默认不导出私人标注，也不导出未公开文章全文。
