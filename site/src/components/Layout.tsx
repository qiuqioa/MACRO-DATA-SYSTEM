import type { ReactNode } from "react";
import { Navbar } from "./Navbar";
import type { PageKey, SiteManifest } from "../utils/types";

interface LayoutProps {
  children: ReactNode;
  currentPage: PageKey;
  loading: boolean;
  manifest: SiteManifest | null;
  onNavigate: (page: PageKey) => void;
}

export function Layout({ children, currentPage, loading, manifest, onNavigate }: LayoutProps) {
  return (
    <div className="app-shell">
      <Navbar currentPage={currentPage} onNavigate={onNavigate} />
      <main className="main-content">
        {loading ? <div className="loading-panel">正在加载静态展示数据…</div> : children}
      </main>
      <footer className="site-footer">
        <div>GitHub Pages 静态展示版</div>
        <div>{manifest?.generated_at ? `数据生成时间：${manifest.generated_at}` : "数据生成时间：未提供"}</div>
      </footer>
    </div>
  );
}
