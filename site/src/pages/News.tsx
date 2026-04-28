import { useMemo, useState } from "react";
import { EmptyState } from "../components/EmptyState";
import { SearchBox } from "../components/SearchBox";
import { TagBadge } from "../components/TagBadge";
import type { NewsItem } from "../utils/types";
import { uniqueValues } from "../utils/filters";

interface NewsProps {
  newsItems: NewsItem[];
}

export function News({ newsItems }: NewsProps) {
  const [keyword, setKeyword] = useState("");
  const [category, setCategory] = useState("");
  const [sourceName, setSourceName] = useState("");
  const [region, setRegion] = useState("");
  const [language, setLanguage] = useState("");
  const [importance, setImportance] = useState("");

  const categories = useMemo(() => uniqueValues(newsItems.map((item) => item.macro_category)), [newsItems]);
  const sourceNames = useMemo(() => uniqueValues(newsItems.map((item) => item.source_name)), [newsItems]);
  const regions = useMemo(() => uniqueValues(newsItems.map((item) => item.country_or_region)), [newsItems]);
  const languages = useMemo(() => uniqueValues(newsItems.map((item) => item.language)), [newsItems]);
  const importanceLevels = useMemo(() => uniqueValues(newsItems.map((item) => item.importance)), [newsItems]);

  const filtered = useMemo(
    () =>
      newsItems.filter((item) => {
        const matchesKeyword = [item.title, item.summary, ...(item.tags ?? [])]
          .join(" ")
          .toLowerCase()
          .includes(keyword.trim().toLowerCase());
        return (
          matchesKeyword &&
          (!category || item.macro_category === category) &&
          (!sourceName || item.source_name === sourceName) &&
          (!region || item.country_or_region === region) &&
          (!language || item.language === language) &&
          (!importance || item.importance === importance)
        );
      }),
    [category, importance, keyword, language, newsItems, region, sourceName],
  );

  return (
    <div className="page-stack">
      <div className="page-header">
        <h1>经济资讯摘要</h1>
        <p>仅展示公开摘要与原文链接，不保存或展示商业媒体全文。</p>
      </div>
      <div className="filter-grid">
        <SearchBox value={keyword} onChange={setKeyword} placeholder="搜索标题、摘要或标签" />
        <select className="filter-select" value={category} onChange={(event) => setCategory(event.target.value)}>
          <option value="">全部分类</option>
          {categories.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
        <select className="filter-select" value={sourceName} onChange={(event) => setSourceName(event.target.value)}>
          <option value="">全部来源</option>
          {sourceNames.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
        <select className="filter-select" value={region} onChange={(event) => setRegion(event.target.value)}>
          <option value="">全部地区</option>
          {regions.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
        <select className="filter-select" value={language} onChange={(event) => setLanguage(event.target.value)}>
          <option value="">全部语言</option>
          {languages.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
        <select className="filter-select" value={importance} onChange={(event) => setImportance(event.target.value)}>
          <option value="">全部重要性</option>
          {importanceLevels.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
      </div>

      {filtered.length === 0 ? (
        <EmptyState title="暂无资讯" description="当前没有符合条件的资讯摘要。" />
      ) : (
        <div className="card-list">
          {filtered.map((item, index) => (
            <article className="content-card" key={`${item.title}-${index}`}>
              <div className="content-card-meta">
                <span>{item.source_name || "未知来源"}</span>
                <span>{item.published_at || "未知时间"}</span>
                <span>{item.importance || "unknown"}</span>
              </div>
              <h3>{item.title}</h3>
              <p>{item.summary || "暂无摘要。"}</p>
              <div className="tag-row">
                {(item.tags ?? []).map((tag) => (
                  <TagBadge key={tag} label={tag} />
                ))}
              </div>
              <p className="muted-text">
                {item.macro_category} | {item.country_or_region} | {item.language}
              </p>
              {item.url ? (
                <a className="text-link" href={item.url} target="_blank" rel="noreferrer">
                  查看原文
                </a>
              ) : null}
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
