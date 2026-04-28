import { useEffect, useMemo, useState } from "react";
import { Layout } from "./components/Layout";
import { loadSiteData } from "./utils/dataLoader";
import type { PageKey, SiteDataBundle } from "./utils/types";
import { Home } from "./pages/Home";
import { Chapters } from "./pages/Chapters";
import { Indicators } from "./pages/Indicators";
import { Sources } from "./pages/Sources";
import { DataFormats } from "./pages/DataFormats";
import { Articles } from "./pages/Articles";
import { News } from "./pages/News";
import { About } from "./pages/About";

const EMPTY_BUNDLE: SiteDataBundle = {
  manifest: null,
  chapters: [],
  indicators: [],
  sources: [],
  dataFormats: [],
  articles: [],
  newsItems: [],
};

function getPageFromHash(hash: string): PageKey {
  const normalized = hash.replace(/^#/, "");
  const candidates: PageKey[] = [
    "home",
    "chapters",
    "indicators",
    "sources",
    "dataFormats",
    "articles",
    "news",
    "about",
  ];
  return candidates.includes(normalized as PageKey) ? (normalized as PageKey) : "home";
}

export default function App() {
  const [siteData, setSiteData] = useState<SiteDataBundle>(EMPTY_BUNDLE);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState<PageKey>(getPageFromHash(window.location.hash));

  useEffect(() => {
    const handleHashChange = () => setPage(getPageFromHash(window.location.hash));
    window.addEventListener("hashchange", handleHashChange);
    return () => window.removeEventListener("hashchange", handleHashChange);
  }, []);

  useEffect(() => {
    let alive = true;
    loadSiteData()
      .then((data) => {
        if (alive) {
          setSiteData(data);
        }
      })
      .finally(() => {
        if (alive) {
          setLoading(false);
        }
      });
    return () => {
      alive = false;
    };
  }, []);

  const content = useMemo(() => {
    switch (page) {
      case "chapters":
        return <Chapters chapters={siteData.chapters} />;
      case "indicators":
        return <Indicators indicators={siteData.indicators} />;
      case "sources":
        return <Sources sources={siteData.sources} />;
      case "dataFormats":
        return <DataFormats dataFormats={siteData.dataFormats} />;
      case "articles":
        return <Articles articles={siteData.articles} />;
      case "news":
        return <News newsItems={siteData.newsItems} />;
      case "about":
        return <About manifest={siteData.manifest} />;
      case "home":
      default:
        return <Home manifest={siteData.manifest} />;
    }
  }, [page, siteData]);

  return (
    <Layout
      currentPage={page}
      loading={loading}
      manifest={siteData.manifest}
      onNavigate={(nextPage) => {
        window.location.hash = nextPage === "home" ? "#home" : `#${nextPage}`;
      }}
    >
      {content}
    </Layout>
  );
}
