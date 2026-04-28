import { useMemo, useState } from "react";
import { DataTable } from "../components/DataTable";
import { SearchBox } from "../components/SearchBox";
import type { SourceItem } from "../utils/types";

interface SourcesProps {
  sources: SourceItem[];
}

export function Sources({ sources }: SourcesProps) {
  const [keyword, setKeyword] = useState("");

  const filtered = useMemo(
    () =>
      sources.filter((item) => JSON.stringify(item).toLowerCase().includes(keyword.trim().toLowerCase())),
    [keyword, sources],
  );

  return (
    <div className="page-stack">
      <div className="page-header">
        <h1>数据源目录</h1>
        <p>展示数据源、机构、站点与可用性说明。</p>
      </div>
      <SearchBox value={keyword} onChange={setKeyword} placeholder="搜索 source_id、机构或网站" />
      <DataTable
        rows={filtered}
        emptyTitle="暂无数据源"
        emptyDescription="当前没有符合条件的数据源配置。"
        columns={[
          { key: "source_id", header: "source_id", render: (row) => row.source_id || "" },
          { key: "source_name_cn", header: "source_name_cn", render: (row) => row.source_name_cn || "" },
          { key: "institution", header: "institution", render: (row) => row.institution || "" },
          { key: "website", header: "website", render: (row) => row.website || "" },
          { key: "data_portal_url", header: "data_portal_url", render: (row) => row.data_portal_url || "" },
          { key: "api_available", header: "api_available", render: (row) => String(row.api_available ?? "") },
          { key: "download_available", header: "download_available", render: (row) => String(row.download_available ?? "") },
          { key: "crawler_status", header: "crawler_status", render: (row) => row.crawler_status || "" },
        ]}
      />
    </div>
  );
}
