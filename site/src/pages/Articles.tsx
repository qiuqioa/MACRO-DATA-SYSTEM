import { useMemo, useState } from "react";
import { EmptyState } from "../components/EmptyState";
import { SearchBox } from "../components/SearchBox";
import { TagBadge } from "../components/TagBadge";
import type { ArticleItem } from "../utils/types";

interface ArticlesProps {
  articles: ArticleItem[];
}

export function Articles({ articles }: ArticlesProps) {
  const [keyword, setKeyword] = useState("");

  const filtered = useMemo(
    () =>
      articles.filter((item) =>
        [item.title, item.chapter_id, item.source, ...(item.tags ?? [])]
          .join(" ")
          .toLowerCase()
          .includes(keyword.trim().toLowerCase()),
      ),
    [articles, keyword],
  );

  return (
    <div className="page-stack">
      <div className="page-header">
        <h1>公开文章列表</h1>
        <p>静态站只展示公开文章的摘要，不展示私人标注，也不公开未授权全文。</p>
      </div>
      <SearchBox value={keyword} onChange={setKeyword} placeholder="搜索文章标题、标签或章节" />

      {filtered.length === 0 ? (
        <EmptyState title="暂无文章" description="当前没有可公开展示的文章元数据。" />
      ) : (
        <div className="card-list">
          {filtered.map((article) => (
            <article className="content-card" key={article.article_id}>
              <div className="content-card-meta">
                <span>{article.date || "未提供日期"}</span>
                <span>{article.chapter_id || "未关联章节"}</span>
              </div>
              <h3>{article.title}</h3>
              <div className="tag-row">
                {(article.tags ?? []).map((tag) => (
                  <TagBadge key={tag} label={tag} />
                ))}
              </div>
              <p>{article.public ? article.excerpt || "暂无摘要。" : "该文章未标记为 public，仅展示标题与基础元信息。"}</p>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
