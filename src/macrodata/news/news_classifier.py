from __future__ import annotations

import re


MACRO_KEYWORDS = {
    "GDP与增长": ["gdp", "growth", "增长", "经济增速", "季度增长", "economic growth"],
    "工业与投资": ["industrial", "investment", "工业", "投资", "制造业"],
    "消费": ["consumption", "retail", "消费", "零售", "demand"],
    "价格": ["inflation", "cpi", "ppi", "通胀", "价格", "物价"],
    "金融": ["credit", "rate", "bank", "liquidity", "金融", "利率", "信贷", "货币政策"],
    "财政": ["fiscal", "budget", "deficit", "财政", "预算", "赤字"],
    "外汇与国际收支": ["fx", "foreign exchange", "balance of payments", "外汇", "国际收支"],
    "贸易": ["trade", "export", "import", "贸易", "出口", "进口"],
    "房地产": ["housing", "property", "real estate", "房地产", "楼市"],
    "就业": ["employment", "labor", "jobs", "失业", "就业", "劳动力"],
    "海外宏观": ["fed", "ecb", "boj", "overseas", "global", "国际经济", "海外", "美联储"],
}

HIGH_IMPORTANCE_KEYWORDS = ["gdp", "cpi", "ppi", "fed", "ecb", "央行", "美联储", "利率决议", "就业", "通胀"]
MEDIUM_IMPORTANCE_KEYWORDS = ["trade", "investment", "retail", "工业", "消费", "出口", "进口", "房地产"]


def classify_macro_category(title: str, summary: str = "") -> str:
    text = f"{title} {summary}".lower()
    for category, keywords in MACRO_KEYWORDS.items():
        if any(keyword.lower() in text for keyword in keywords):
            return category
    return "其他"


def infer_language(text: str) -> str:
    if re.search(r"[\u4e00-\u9fff]", text):
        return "zh"
    if re.search(r"[A-Za-z]", text):
        return "en"
    return "unknown"


def assign_importance(title: str, summary: str = "") -> str:
    text = f"{title} {summary}".lower()
    if any(keyword.lower() in text for keyword in HIGH_IMPORTANCE_KEYWORDS):
        return "high"
    if any(keyword.lower() in text for keyword in MEDIUM_IMPORTANCE_KEYWORDS):
        return "medium"
    return "low"


def tag_news_item(item: dict) -> dict:
    title = str(item.get("title", ""))
    summary = str(item.get("summary", ""))
    macro_category = item.get("macro_category") or classify_macro_category(title, summary)
    language = item.get("language") or infer_language(f"{title} {summary}")
    importance = item.get("importance") or assign_importance(title, summary)

    tags = item.get("tags") or []
    if isinstance(tags, str):
        tags = [part.strip() for part in re.split(r"[;,|]", tags) if part.strip()]
    tags = list(dict.fromkeys([*tags, macro_category]))

    tagged_item = item.copy()
    tagged_item["macro_category"] = macro_category
    tagged_item["language"] = language
    tagged_item["importance"] = importance
    tagged_item["tags"] = tags
    return tagged_item
