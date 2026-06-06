"""Base collector interface."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any

logger = logging.getLogger(__name__)


class BaseCollector(ABC):
    """Abstract base for all system data collectors."""

    name: str = "base"

    @abstractmethod
    def collect(self) -> dict[str, Any]:
        ...

    def safe_collect(self) -> dict[str, Any]:
        try:
            return self.collect()
        except Exception as exc:
            logger.warning("Collector %s failed: %s", self.name, exc)
            return {"error": str(exc), "_collector": self.name}
