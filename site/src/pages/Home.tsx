import { ChartPlaceholder } from "../components/ChartPlaceholder";
import type { SiteManifest } from "../utils/types";

interface HomeProps {
  manifest: SiteManifest | null;
}

const cards = [
  { title: "章节目录", description: "查看学习章节与笔记摘要。", hash: "#chapters" },
  { title: "指标目录", description: "查看配置中的指标元数据。", hash: "#indicators" },
  { title: "数据源", description: "查看数据源与采集方式说明。", hash: "#sources" },
  { title: "数据格式", description: "查看文件结构与字段格式说明。", hash: "#dataFormats" },
  { title: "文章", description: "查看公开文章目录与摘要。", hash: "#articles" },
  { title: "资讯", description: "查看经济资讯摘要列表。", hash: "#news" },
];

export function Home({ manifest }: HomeProps) {
  return (
    <div className="page-stack">
      <section className="hero-card">
        <p className="eyebrow">GitHub Pages 静态展示版</p>
        <h1>宏观经济数据分析学习系统</h1>
        <p>
          这是面向公开展示的静态网站版本。章节目录、指标目录、数据源、数据格式、公开文章与资讯摘要可以直接浏览。
          本地交互分析、回归实验室与文章标注请使用 Streamlit 版。
        </p>
        <div className="hero-meta">
          <span>数据更新时间：{manifest?.generated_at || "未提供"}</span>
          <span>版本：{manifest?.version || "0.1.0"}</span>
        </div>
      </section>

      <section className="card-grid">
        {cards.map((card) => (
          <a key={card.hash} className="feature-card" href={card.hash}>
            <h3>{card.title}</h3>
            <p>{card.description}</p>
          </a>
        ))}
      </section>

      <ChartPlaceholder
        title="轻量静态图表预留区"
        description="未来可以把关键指标摘要或回归实验输出的轻量图表数据导出为 JSON，在此处进行公开展示。"
      />
    </div>
  );
}
