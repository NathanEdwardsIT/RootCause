"""Software repair center - multi-step suite orchestration."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Callable

from rootcause.core.repair.repair_catalog import REPAIR_SUITES, SUITE_BY_ID
from rootcause.core.repair.repair_executor import RepairExecutor
from rootcause.core.repair.repair_models import RepairSuite
from rootcause.database.session import get_session
from rootcause.database.models import RepairAction
from rootcause.utils.admin import is_admin

logger = logging.getLogger(__name__)

# Backward-compatible alias used across UI and workflows
RepairDefinition = RepairSuite


class RepairEngine:
    """Executes comprehensive repair suites with logging and progress tracking."""

    def __init__(self) -> None:
        self._catalog = SUITE_BY_ID
        self._executor = RepairExecutor()
        self._progress_callback: Callable[[dict[str, Any]], None] | None = None

    def set_progress_callback(self, callback: Callable[[dict[str, Any]], None] | None) -> None:
        self._progress_callback = callback
        self._executor.set_progress_callback(callback)

    def list_repairs(self, category: str | None = None) -> list[RepairSuite]:
        if category:
            return [s for s in REPAIR_SUITES if s.category == category]
        return list(REPAIR_SUITES)

    def get_repair(self, repair_id: str) -> RepairSuite | None:
        return self._catalog.get(repair_id)

    def get_categories(self) -> list[str]:
        return sorted({s.category for s in REPAIR_SUITES})

    def execute(
        self,
        repair_id: str,
        *,
        create_restore_point: bool | None = None,
    ) -> dict[str, Any]:
        suite = self._catalog.get(repair_id)
        if not suite:
            return {"success": False, "error": f"Unknown repair suite: {repair_id}"}

        if suite.requires_admin and not is_admin():
            return {
                "success": False,
                "repair_id": repair_id,
                "error": "Administrator privileges required. Restart as administrator.",
            }

        logger.info("Starting repair suite: %s (%d steps)", suite.name, suite.step_count)

        action = RepairAction(
            repair_id=repair_id,
            name=suite.name,
            risk_level=suite.risk_level,
            status="running",
        )
        session = get_session()
        session.add(action)
        session.commit()

        try:
            result = self._executor.execute(suite, create_restore_point=create_restore_point)
            action.status = "completed" if result.get("success") else "failed"
            action.output = result.get("output", "")[:50000]
            action.executed_at = datetime.now(timezone.utc)
            session.commit()
            return result
        except Exception as exc:
            action.status = "failed"
            action.output = str(exc)
            session.commit()
            logger.error("Repair suite %s failed: %s", repair_id, exc)
            return {"success": False, "repair_id": repair_id, "error": str(exc)}


# Legacy export for imports expecting REPAIR_CATALOG
REPAIR_CATALOG = REPAIR_SUITES
