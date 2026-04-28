export type PageKey =
  | "home"
  | "chapters"
  | "indicators"
  | "sources"
  | "dataFormats"
  | "articles"
  | "news"
  | "about";

export interface SiteManifest {
  project_name: string;
  generated_at: string;
  description: string;
  version: string;
  data_notice: string;
}

export interface ChapterItem {
  chapter_id: string;
  title_cn: string;
  title_en: string;
  status: string;
  description: string;
  note_excerpt: string;
  note_path: string;
}

export interface IndicatorItem {
  [key: string]: unknown;
  indicator_id: string;
  chapter_id?: string;
  name_cn?: string;
  category?: string;
  source_name?: string;
  frequency?: string;
  unit?: string;
  update_frequency?: string;
  status?: string;
}

export interface SourceItem {
  [key: string]: unknown;
  source_id: string;
  source_name_cn?: string;
  institution?: string;
  website?: string;
  data_portal_url?: string;
  api_available?: string | boolean | null;
  download_available?: string | boolean | null;
  crawler_status?: string;
}

export interface DataFormatItem {
  [key: string]: unknown;
  format_id?: string;
  chapter_id?: string;
  source_id?: string;
  file_type?: string;
  time_column?: string;
  value_columns?: string;
  dimension_columns?: string;
  notes?: string;
}

export interface ArticleItem {
  article_id: string;
  title: string;
  date: string;
  tags: string[];
  chapter_id: string;
  source: string;
  excerpt: string;
  public: boolean;
}

export interface NewsItem {
  title: string;
  source_name: string;
  url: string;
  published_at: string;
  summary: string;
  tags: string[];
  macro_category: string;
  country_or_region: string;
  language: string;
  importance: string;
}

export interface SiteDataBundle {
  manifest: SiteManifest | null;
  chapters: ChapterItem[];
  indicators: IndicatorItem[];
  sources: SourceItem[];
  dataFormats: DataFormatItem[];
  articles: ArticleItem[];
  newsItems: NewsItem[];
}
