import type {
  ArticleItem,
  ChapterItem,
  DataFormatItem,
  IndicatorItem,
  NewsItem,
  SiteDataBundle,
  SiteManifest,
  SourceItem,
} from "./types";

const baseUrl = import.meta.env.BASE_URL;

async function loadJson<T>(filename: string, fallback: T): Promise<T> {
  try {
    const response = await fetch(`${baseUrl}data/${filename}`);
    if (!response.ok) {
      return fallback;
    }
    return (await response.json()) as T;
  } catch {
    return fallback;
  }
}

export async function loadSiteData(): Promise<SiteDataBundle> {
  const [manifest, chapters, indicators, sources, dataFormats, articles, newsItems] =
    await Promise.all([
      loadJson<SiteManifest | null>("site_manifest.json", null),
      loadJson<ChapterItem[]>("chapters.json", []),
      loadJson<IndicatorItem[]>("indicators.json", []),
      loadJson<SourceItem[]>("sources.json", []),
      loadJson<DataFormatItem[]>("data_formats.json", []),
      loadJson<ArticleItem[]>("articles.json", []),
      loadJson<NewsItem[]>("news_items.json", []),
    ]);

  return {
    manifest,
    chapters,
    indicators,
    sources,
    dataFormats,
    articles,
    newsItems,
  };
}
