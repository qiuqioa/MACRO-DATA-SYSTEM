import { useMemo, useState } from "react";
import { EmptyState } from "../components/EmptyState";
import { SearchBox } from "../components/SearchBox";
import type { ChapterItem } from "../utils/types";
import { uniqueValues } from "../utils/filters";

interface ChaptersProps {
  chapters: ChapterItem[];
}

export function Chapters({ chapters }: ChaptersProps) {
  const [keyword, setKeyword] = useState("");
  const [status, setStatus] = useState("");
  const statuses = useMemo(() => uniqueValues(chapters.map((item) => item.status)), [chapters]);

  const filtered = useMemo(
    () =>
      chapters.filter((item) => {
        const matchesKeyword = [item.chapter_id, item.title_cn, item.title_en, item.description, item.note_excerpt]
          .join(" ")
          .toLowerCase()
          .includes(keyword.trim().toLowerCase());
        const matchesStatus = !status || item.status === status;
        return matchesKeyword && matchesStatus;
      }),
    [chapters, keyword, status],
  );

  return (
    <div className="page-stack">
      <div className="page-header">
        <h1>章节目录</h1>
        <p>展示现有章节配置、简介和笔记摘要。</p>
      </div>
      <div className="filter-row">
        <SearchBox value={keyword} onChange={setKeyword} placeholder="搜索章节标题、描述或笔记摘要" />
        <select className="filter-select" value={status} onChange={(event) => setStatus(event.target.value)}>
          <option value="">全部状态</option>
          {statuses.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
      </div>

      {filtered.length === 0 ? (
        <EmptyState title="暂无章节内容" description="当前没有符合条件的章节，或章节仍处于占位阶段。" />
      ) : (
        <div className="card-list">
          {filtered.map((chapter) => (
            <article className="content-card" key={chapter.chapter_id}>
              <div className="content-card-meta">
                <span>{chapter.chapter_id}</span>
                <span>{chapter.status || "unknown"}</span>
              </div>
              <h3>{chapter.title_cn || chapter.title_en || chapter.chapter_id}</h3>
              <p>{chapter.description || "暂无描述。"}</p>
              <p className="muted-text">{chapter.note_excerpt || "暂无笔记摘要。"}</p>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
