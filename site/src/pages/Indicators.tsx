import { useMemo, useState } from "react";
import { DataTable } from "../components/DataTable";
import { SearchBox } from "../components/SearchBox";
import type { IndicatorItem } from "../utils/types";
import { uniqueValues } from "../utils/filters";

interface IndicatorsProps {
  indicators: IndicatorItem[];
}

export function Indicators({ indicators }: IndicatorsProps) {
  const [keyword, setKeyword] = useState("");
  const [chapterId, setChapterId] = useState("");
  const [frequency, setFrequency] = useState("");
  const [sourceId, setSourceId] = useState("");
  const [category, setCategory] = useState("");

  const chapterIds = useMemo(() => uniqueValues(indicators.map((item) => String(item.chapter_id ?? ""))), [indicators]);
  const frequencies = useMemo(() => uniqueValues(indicators.map((item) => String(item.frequency ?? ""))), [indicators]);
  const sourceIds = useMemo(() => uniqueValues(indicators.map((item) => String(item.source_id ?? ""))), [indicators]);
  const categories = useMemo(() => uniqueValues(indicators.map((item) => String(item.category ?? ""))), [indicators]);

  const filtered = useMemo(
    () =>
      indicators.filter((item) => {
        const text = JSON.stringify(item).toLowerCase();
        return (
          text.includes(keyword.trim().toLowerCase()) &&
          (!chapterId || item.chapter_id === chapterId) &&
          (!frequency || item.frequency === frequency) &&
          (!sourceId || String(item.source_id ?? "") === sourceId) &&
          (!category || item.category === category)
        );
      }),
    [category, chapterId, frequency, indicators, keyword, sourceId],
  );

  return (
    <div className="page-stack">
      <div className="page-header">
        <h1>指标目录</h1>
        <p>展示当前配置中可读取到的全部指标元数据。</p>
      </div>
      <div className="filter-grid">
        <SearchBox value={keyword} onChange={setKeyword} placeholder="搜索指标关键词" />
        <select className="filter-select" value={chapterId} onChange={(event) => setChapterId(event.target.value)}>
          <option value="">全部章节</option>
          {chapterIds.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
        <select className="filter-select" value={frequency} onChange={(event) => setFrequency(event.target.value)}>
          <option value="">全部频率</option>
          {frequencies.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
        <select className="filter-select" value={sourceId} onChange={(event) => setSourceId(event.target.value)}>
          <option value="">全部 source_id</option>
          {sourceIds.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
        <select className="filter-select" value={category} onChange={(event) => setCategory(event.target.value)}>
          <option value="">全部分类</option>
          {categories.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
      </div>

      <DataTable
        rows={filtered}
        emptyTitle="暂无指标数据"
        emptyDescription="当前没有符合条件的指标元数据。"
        columns={[
          { key: "indicator_id", header: "indicator_id", render: (row) => row.indicator_id || "" },
          { key: "name_cn", header: "name_cn", render: (row) => row.name_cn || "" },
          { key: "category", header: "category", render: (row) => row.category || "" },
          { key: "source_name", header: "source_name", render: (row) => row.source_name || "" },
          { key: "frequency", header: "frequency", render: (row) => row.frequency || "" },
          { key: "unit", header: "unit", render: (row) => row.unit || "" },
          { key: "update_frequency", header: "update_frequency", render: (row) => row.update_frequency || "" },
          { key: "status", header: "status", render: (row) => row.status || "" },
        ]}
      />
    </div>
  );
}
