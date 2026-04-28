from abc import ABC, abstractmethod
from typing import Any


class BaseIngestAdapter(ABC):
    """Abstract interface for future data ingestion adapters."""

    @abstractmethod
    def fetch_raw(self) -> Any:
        raise NotImplementedError

    @abstractmethod
    def save_raw(self, raw_data: Any) -> Any:
        raise NotImplementedError

    @abstractmethod
    def parse_raw(self, raw_data: Any) -> Any:
        raise NotImplementedError

    def run(self) -> Any:
        raw_data = self.fetch_raw()
        self.save_raw(raw_data)
        return self.parse_raw(raw_data)
