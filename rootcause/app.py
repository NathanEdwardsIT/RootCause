"""Application orchestrator - wires together all subsystems."""

from __future__ import annotations

import logging
from typing import Optional

from rootcause.config import LOGS_DIR
from rootcause.database.session import init_database, get_session
from rootcause.knowledge.base_data import seed_knowledge_base
from rootcause.core.engine.diagnostic_engine import DiagnosticEngine
from rootcause.core.analysis.health_scorer import HealthScorer
from rootcause.core.repair.repair_engine import RepairEngine
from rootcause.collectors.orchestrator import CollectionOrchestrator
from rootcause.reports.pdf_generator import PDFReportGenerator
from rootcause.ui.main_window import MainWindow

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler(LOGS_DIR / "rootcause.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


class RootCauseApp:
    """Central application controller."""

    def __init__(self) -> None:
        logger.info("Initializing RootCause v%s", __import__("rootcause").__version__)
        init_database()
        seed_knowledge_base()

        self.diagnostic_engine = DiagnosticEngine()
        self.health_scorer = HealthScorer()
        self.repair_engine = RepairEngine()
        self.collector = CollectionOrchestrator()
        self.report_generator = PDFReportGenerator()

        self._cached_snapshot: Optional[dict] = None
        self._cached_health: Optional[dict] = None

        self.window = MainWindow(self)

    def show(self) -> None:
        self.window.show()

    def run_full_collection(self) -> dict:
        """Collect all system data and cache results."""
        logger.info("Starting full system collection")
        self._cached_snapshot = self.collector.collect_all()
        self._cached_health = self.health_scorer.calculate(self._cached_snapshot)
        return self._cached_snapshot

    @property
    def snapshot(self) -> dict:
        if self._cached_snapshot is None:
            self.run_full_collection()
        return self._cached_snapshot  # type: ignore[return-value]

    @property
    def health(self) -> dict:
        if self._cached_health is None:
            self.run_full_collection()
        return self._cached_health  # type: ignore[return-value]

    def get_session(self):
        return get_session()
