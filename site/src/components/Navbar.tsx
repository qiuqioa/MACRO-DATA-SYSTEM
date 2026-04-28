import type { PageKey } from "../utils/types";

const NAV_ITEMS: Array<{ key: PageKey; label: string }> = [
  { key: "home", label: "首页" },
  { key: "chapters", label: "章节" },
  { key: "indicators", label: "指标" },
  { key: "sources", label: "数据源" },
  { key: "dataFormats", label: "数据格式" },
  { key: "articles", label: "文章" },
  { key: "news", label: "资讯" },
  { key: "about", label: "关于" },
];

interface NavbarProps {
  currentPage: PageKey;
  onNavigate: (page: PageKey) => void;
}

export function Navbar({ currentPage, onNavigate }: NavbarProps) {
  return (
    <nav className="navbar">
      <div className="navbar-brand">宏观经济数据分析学习系统</div>
      <div className="navbar-links">
        {NAV_ITEMS.map((item) => (
          <button
            key={item.key}
            className={item.key === currentPage ? "nav-link active" : "nav-link"}
            onClick={() => onNavigate(item.key)}
            type="button"
          >
            {item.label}
          </button>
        ))}
      </div>
    </nav>
  );
}
