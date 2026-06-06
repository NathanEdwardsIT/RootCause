"""Orchestrates all collectors into a unified system snapshot."""

from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from typing import Any, Callable

from rootcause.collectors.system import SystemCollector
from rootcause.collectors.hardware import HardwareCollector
from rootcause.collectors.network import NetworkCollector
from rootcause.collectors.software import SoftwareCollector
from rootcause.collectors.events import EventLogCollector

logger = logging.getLogger(__name__)


class CollectionOrchestrator:
    """Runs all collectors and assembles a complete system snapshot."""

    def __init__(self) -> None:
        self._collectors = [
            SystemCollector(),
            HardwareCollector(),
            NetworkCollector(),
            SoftwareCollector(),
            EventLogCollector(),
        ]
        self._progress_callback: Callable[[str, int, int], None] | None = None

    def set_progress_callback(self, callback: Callable[[str, int, int], None]) -> None:
        self._progress_callback = callback

    def collect_all(self) -> dict[str, Any]:
        snapshot: dict[str, Any] = {
            "collected_at": datetime.now(timezone.utc).isoformat(),
            "platform": "Windows",
        }
        total = len(self._collectors)
        completed = 0

        with ThreadPoolExecutor(max_workers=total) as pool:
            futures = {
                pool.submit(collector.safe_collect): collector
                for collector in self._collectors
            }
            for future in as_completed(futures):
                collector = futures[future]
                completed += 1
                if self._progress_callback:
                    self._progress_callback(collector.name, completed, total)
                logger.info("Collecting: %s", collector.name)
                snapshot[collector.name] = future.result()
        return snapshot

    def collect_category(self, category: str) -> dict[str, Any]:
        mapping = {
            "system": [SystemCollector()],
            "hardware": [HardwareCollector()],
            "network": [NetworkCollector()],
            "software": [SoftwareCollector()],
            "events": [EventLogCollector()],
        }
        collectors = mapping.get(category, self._collectors)
        result = {}
        for collector in collectors:
            result[collector.name] = collector.safe_collect()
        return result
