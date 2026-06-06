"""Application orchestrator - wires together all subsystems."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from rootcause.config import LOGS_DIR, DATA_DIR
from rootcause.database.session import init_database, get_session
from rootcause.database.repositories import SnapshotRepository
from rootcause.knowledge.base_data import seed_knowledge_base
from rootcause.core.engine.diagnostic_engine import DiagnosticEngine
from rootcause.core.analysis.health_scorer import HealthScorer
from rootcause.core.repair.repair_engine import RepairEngine
from rootcause.collectors.orchestrator import CollectionOrchestrator
from rootcause.reports.pdf_generator import PDFReportGenerator
from rootcause.ui.main_window import MainWindow
from rootcause.utils.settings import AppSettings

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

        self.settings = AppSettings()
        self.diagnostic_engine = DiagnosticEngine()
        self.health_scorer = HealthScorer()
        self.repair_engine = RepairEngine()
        self.collector = CollectionOrchestrator()
        self.report_generator = PDFReportGenerator()

        self._cached_snapshot: Optional[dict] = None
        self._cached_health: Optional[dict] = None
        self._cached_snapshot_id: Optional[int] = None

        self._load_latest_snapshot()
        self.window = MainWindow(self)
        if self.settings.auto_scan_on_startup and self._cached_snapshot is None:
            self.window.schedule_startup_scan()

    def show(self) -> None:
        self.window.show()

    def _load_latest_snapshot(self) -> None:
        session = get_session()
        snap = SnapshotRepository(session).get_latest()
        if snap and snap.data:
            self._cached_snapshot = snap.data
            self._cached_health = self.health_scorer.calculate(snap.data)
            self._cached_snapshot_id = snap.id
            logger.info("Loaded snapshot #%s from database", snap.id)

    def run_full_collection(self) -> dict:
        """Collect all system data, cache results, and persist to database."""
        logger.info("Starting full system collection")
        self._cached_snapshot = self.collector.collect_all()
        self._cached_health = self.health_scorer.calculate(self._cached_snapshot)
        self._persist_snapshot()
        return self._cached_snapshot

    def _persist_snapshot(self) -> None:
        if not self._cached_snapshot or not self._cached_health:
            return
        session = get_session()
        repo = SnapshotRepository(session)
        snap = repo.save(
            self._cached_snapshot,
            self._cached_health["overall"],
            self._cached_health.get("breakdown", {}),
        )
        self._cached_snapshot_id = snap.id
        logger.info("Saved snapshot #%s", snap.id)

    @property
    def has_snapshot(self) -> bool:
        return self._cached_snapshot is not None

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

    def list_snapshots(self, limit: int = 20):
        return SnapshotRepository(get_session()).list_recent(limit)

    def export_snapshot_json(self, path: Path | None = None) -> Path:
        """Export the current snapshot and health data to a JSON file."""
        if not self._cached_snapshot:
            raise ValueError("No snapshot available to export")
        export_dir = DATA_DIR / "exports"
        export_dir.mkdir(parents=True, exist_ok=True)
        if path is None:
            stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            path = export_dir / f"snapshot_{stamp}.json"
        payload = {
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "snapshot_id": self._cached_snapshot_id,
            "health": self._cached_health,
            "snapshot": self._cached_snapshot,
        }
        path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
        logger.info("Exported snapshot to %s", path)
        return path

    def compare_snapshots(self, id_a: int, id_b: int) -> dict[str, Any]:
        """Compare two saved snapshots by database ID (auto-orders by date)."""
        repo = SnapshotRepository(get_session())
        snap_a = repo.get_by_id(id_a)
        snap_b = repo.get_by_id(id_b)
        if not snap_a or not snap_b:
            raise ValueError("One or both snapshots not found")

        if snap_a.created_at and snap_b.created_at and snap_a.created_at > snap_b.created_at:
            older, newer = snap_b, snap_a
        else:
            older, newer = snap_a, snap_b

        older_health = older.health_score or 0
        newer_health = newer.health_score or 0
        older_issues = set(
            i.get("title", "") for i in
            self.health_scorer.calculate(older.data).get("issues", [])
        )
        newer_issues = set(
            i.get("title", "") for i in
            self.health_scorer.calculate(newer.data).get("issues", [])
        )

        return {
            "older": {"id": older.id, "score": older_health, "at": older.created_at},
            "newer": {"id": newer.id, "score": newer_health, "at": newer.created_at},
            "score_delta": round(newer_health - older_health, 1),
            "resolved": sorted(older_issues - newer_issues),
            "new_issues": sorted(newer_issues - older_issues),
        }

    def notify_if_needed(self) -> None:
        """Show a notification when enabled and health score is low."""
        if not self.settings.notifications_enabled or not self._cached_health:
            return
        score = self._cached_health.get("overall", 100)
        if score < 60:
            from PyQt6.QtWidgets import QMessageBox
            if self.window:
                QMessageBox.warning(
                    self.window,
                    "System Health Alert",
                    f"Health score is {score:.0f}/100 ({self._cached_health.get('grade', '')}). "
                    "Review findings on the Dashboard or System Health page.",
                )
