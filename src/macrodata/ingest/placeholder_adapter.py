from typing import Any

from macrodata.ingest.base import BaseIngestAdapter


class PlaceholderIngestAdapter(BaseIngestAdapter):
    message = "当前阶段尚未实现真实数据抓取。"

    def fetch_raw(self) -> str:
        return self.message

    def save_raw(self, raw_data: Any) -> None:
        return None

    def parse_raw(self, raw_data: Any) -> dict[str, str]:
        return {"status": "placeholder", "message": self.message}
