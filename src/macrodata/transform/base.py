from abc import ABC, abstractmethod
from typing import Any


class BaseTransformer(ABC):
    """Abstract interface for future data transformers."""

    @abstractmethod
    def validate_input(self, data: Any) -> bool:
        raise NotImplementedError

    @abstractmethod
    def transform(self, data: Any) -> Any:
        raise NotImplementedError

    @abstractmethod
    def save_processed(self, data: Any) -> Any:
        raise NotImplementedError
