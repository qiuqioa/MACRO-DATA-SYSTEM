import type { SiteManifest } from "../utils/types";

interface AboutProps {
  manifest: SiteManifest | null;
}

export function About({ manifest }: AboutProps) {
  return (
    <div className="page-stack">
      <div className="page-header">
        <h1>关于</h1>
        <p>介绍静态版用途、本地版差异、数据使用说明与更新流程。</p>
      </div>

      <section className="content-card">
        <h3>项目结构</h3>
        <p>静态版位于 `site/`，通过读取 `site/public/data/*.json` 展示轻量目录与摘要信息。</p>
      </section>

      <section className="content-card">
        <h3>本地版与静态版区别</h3>
        <p>Streamlit 本地版用于交互分析、回归实验室和标注。GitHub Pages 静态版用于公开展示目录、摘要和说明文档。</p>
      </section>

      <section className="content-card">
        <h3>数据版权与使用说明</h3>
        <p>静态版不公开私人标注、不导出原始大数据，也不保存商业媒体全文。资讯仅展示摘要和原文链接。</p>
      </section>

      <section className="content-card">
        <h3>如何在本地运行 Streamlit</h3>
        <p>在项目根目录执行 `streamlit run app_streamlit/app.py`。</p>
      </section>

      <section className="content-card">
        <h3>如何更新静态网站数据</h3>
        <p>先运行 `python scripts/export_static_site_data.py`，再在 `site/` 目录执行 `npm run build`。</p>
        <p>当前数据版本：{manifest?.version || "0.1.0"}</p>
      </section>
    </div>
  );
}
