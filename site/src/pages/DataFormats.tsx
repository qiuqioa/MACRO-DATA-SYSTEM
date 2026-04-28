import { useMemo, useState } from "react";
import { DataTable } from "../components/DataTable";
import type { DataFormatItem } from "../utils/types";
import { uniqueValues } from "../utils/filters";

interface DataFormatsProps {
  dataFormats: DataFormatItem[];
}

export function DataFormats({ dataFormats }: DataFormatsProps) {
  const [chapterId, setChapterId] = useState("");
  const [sourceId, setSourceId] = useState("");
  const [fileType, setFileType] = useState("");

  const chapterIds = useMemo(() => uniqueValues(dataFormats.map((item) => String(item.chapter_id ?? ""))), [dataFormats]);
  const sourceIds = useMemo(() => uniqueValues(dataFormats.map((item) => String(item.source_id ?? ""))), [dataFormats]);
  const fileTypes = useMemo(() => uniqueValues(dataFormats.map((item) => String(item.file_type ?? ""))), [dataFormats]);

  const filtered = useMemo(
    () =>
      dataFormats.filter(
        (item) =>
          (!chapterId || item.chapter_id === chapterId) &&
          (!sourceId || item.source_id === sourceId) &&
          (!fileType || item.file_type === fileType),
      ),
    [chapterId, dataFormats, fileType, sourceId],
  );

  return (
    <div className="page-stack">
      <div className="page-header">
        <h1>数据格式说明</h1>
        <p>展示数据文件类型、字段结构与时间列配置。</p>
      </div>
      <div className="filter-row">
        <select className="filter-select" value={chapterId} onChange={(event) => setChapterId(event.target.value)}>
          <option value="">全部章节</option>
          {chapterIds.map((item) => (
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
        <select className="filter-select" value={fileType} onChange={(event) => setFileType(event.target.value)}>
          <option value="">全部 file_type</option>
          {fileTypes.map((item) => (
            <option key={item} value={item}>
              {item}
            </option>
          ))}
        </select>
      </div>
      <DataTable
        rows={filtered}
        emptyTitle="暂无数据格式说明"
        emptyDescription="当前没有符合条件的数据格式配置。"
        columns={[
          { key: "format_id", header: "format_id", render: (row) => String(row.format_id ?? "") },
          { key: "chapter_id", header: "chapter_id", render: (row) => String(row.chapter_id ?? "") },
          { key: "source_id", header: "source_id", render: (row) => String(row.source_id ?? "") },
          { key: "file_type", header: "file_type", render: (row) => String(row.file_type ?? "") },
          { key: "time_column", header: "time_column", render: (row) => String(row.time_column ?? "") },
          { key: "value_columns", header: "value_columns", render: (row) => String(row.value_columns ?? "") },
          { key: "dimension_columns", header: "dimension_columns", render: (row) => String(row.dimension_columns ?? "") },
          { key: "notes", header: "notes", render: (row) => String(row.notes ?? "") },
        ]}
      />
    </div>
  );
}
