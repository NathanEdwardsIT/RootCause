"""Software repair center - guided repair workflows."""

from __future__ import annotations

import logging
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable

from rootcause.database.session import get_session
from rootcause.database.models import RepairAction

logger = logging.getLogger(__name__)


@dataclass
class RepairDefinition:
    id: str
    name: str
    description: str
    category: str
    risk_level: str
    expected_outcome: str
    command: list[str] | None = None
    powershell: str | None = None
    requires_admin: bool = True
    estimated_time: str = "1-5 minutes"


REPAIR_CATALOG: list[RepairDefinition] = [
    RepairDefinition(
        id="dns_flush",
        name="Flush DNS Cache",
        description="Clears the DNS resolver cache to fix name resolution issues.",
        category="Network",
        risk_level="Low",
        expected_outcome="DNS cache cleared; hostname resolution refreshed",
        command=["ipconfig", "/flushdns"],
        requires_admin=False,
        estimated_time="< 1 minute",
    ),
    RepairDefinition(
        id="network_stack_reset",
        name="Reset Network Stack",
        description="Resets Winsock and TCP/IP stack to default settings.",
        category="Network",
        risk_level="Medium",
        expected_outcome="Network stack reset; may require restart",
        command=["netsh", "winsock", "reset"],
        requires_admin=True,
        estimated_time="1-2 minutes",
    ),
    RepairDefinition(
        id="winsock_reset",
        name="Winsock Catalog Reset",
        description="Resets the Winsock catalog to fix socket connectivity issues.",
        category="Network",
        risk_level="Medium",
        expected_outcome="Winsock catalog restored to clean state",
        command=["netsh", "winsock", "reset"],
        requires_admin=True,
    ),
    RepairDefinition(
        id="ip_reset",
        name="Reset TCP/IP Stack",
        description="Resets TCP/IP to fix persistent connectivity problems.",
        category="Network",
        risk_level="Medium",
        expected_outcome="TCP/IP configuration reset to defaults",
        command=["netsh", "int", "ip", "reset"],
        requires_admin=True,
    ),
    RepairDefinition(
        id="sfc_scan",
        name="System File Checker (SFC)",
        description="Scans and repairs corrupted Windows system files.",
        category="Windows",
        risk_level="Low",
        expected_outcome="Corrupted system files identified and repaired",
        command=["sfc", "/scannow"],
        requires_admin=True,
        estimated_time="10-30 minutes",
    ),
    RepairDefinition(
        id="dism_restore",
        name="DISM Image Repair",
        description="Repairs the Windows component store using DISM.",
        category="Windows",
        risk_level="Low",
        expected_outcome="Windows image health restored",
        command=["DISM", "/Online", "/Cleanup-Image", "/RestoreHealth"],
        requires_admin=True,
        estimated_time="15-45 minutes",
    ),
    RepairDefinition(
        id="windows_update_reset",
        name="Reset Windows Update",
        description="Stops update services, clears cache, and restarts update components.",
        category="Windows",
        risk_level="Medium",
        expected_outcome="Windows Update services reset and cache cleared",
        powershell=(
            "Stop-Service wuauserv,bits,cryptsvc -Force; "
            "Rename-Item C:\\Windows\\SoftwareDistribution SoftwareDistribution.old -ErrorAction SilentlyContinue; "
            "Start-Service wuauserv,bits,cryptsvc"
        ),
        requires_admin=True,
        estimated_time="2-5 minutes",
    ),
    RepairDefinition(
        id="temp_cleanup",
        name="Clean Temporary Files",
        description="Removes temporary files to free disk space.",
        category="Performance",
        risk_level="Low",
        expected_outcome="Temporary files removed; disk space recovered",
        powershell=(
            "Remove-Item -Path $env:TEMP\\* -Recurse -Force -ErrorAction SilentlyContinue; "
            "Remove-Item -Path C:\\Windows\\Temp\\* -Recurse -Force -ErrorAction SilentlyContinue"
        ),
        requires_admin=True,
        estimated_time="1-5 minutes",
    ),
    RepairDefinition(
        id="browser_reset_edge",
        name="Reset Microsoft Edge",
        description="Clears Edge cache and resets browser settings.",
        category="Browser",
        risk_level="Low",
        expected_outcome="Edge cache cleared; browsing data reset",
        powershell=(
            "Remove-Item -Path \"$env:LOCALAPPDATA\\Microsoft\\Edge\\User Data\\Default\\Cache\\*\" "
            "-Recurse -Force -ErrorAction SilentlyContinue"
        ),
        requires_admin=False,
    ),
    RepairDefinition(
        id="audio_service_restart",
        name="Restart Audio Services",
        description="Restarts Windows Audio and AudioEndpointBuilder services.",
        category="Audio",
        risk_level="Low",
        expected_outcome="Audio services restarted; sound may resume",
        powershell="Restart-Service Audiosrv,AudioEndpointBuilder -Force",
        requires_admin=True,
        estimated_time="< 1 minute",
    ),
    RepairDefinition(
        id="print_spooler_reset",
        name="Reset Print Spooler",
        description="Stops and restarts the print spooler service.",
        category="Peripheral",
        risk_level="Low",
        expected_outcome="Print spooler reset; printing issues may be resolved",
        powershell="Restart-Service Spooler -Force",
        requires_admin=True,
    ),
]


class RepairEngine:
    """Executes repair operations with logging and tracking."""

    def __init__(self) -> None:
        self._catalog = {r.id: r for r in REPAIR_CATALOG}
        self._progress_callback: Callable[[str, str], None] | None = None

    def set_progress_callback(self, callback: Callable[[str, str], None]) -> None:
        self._progress_callback = callback

    def list_repairs(self, category: str | None = None) -> list[RepairDefinition]:
        if category:
            return [r for r in REPAIR_CATALOG if r.category == category]
        return list(REPAIR_CATALOG)

    def get_repair(self, repair_id: str) -> RepairDefinition | None:
        return self._catalog.get(repair_id)

    def execute(self, repair_id: str) -> dict[str, Any]:
        repair = self._catalog.get(repair_id)
        if not repair:
            return {"success": False, "error": f"Unknown repair: {repair_id}"}

        logger.info("Executing repair: %s", repair.name)
        if self._progress_callback:
            self._progress_callback(repair_id, "starting")

        action = RepairAction(
            repair_id=repair_id,
            name=repair.name,
            risk_level=repair.risk_level,
            status="running",
        )
        session = get_session()
        session.add(action)
        session.commit()

        try:
            output = self._run_repair(repair)
            action.status = "completed"
            action.output = output
            action.executed_at = datetime.now(timezone.utc)
            session.commit()
            if self._progress_callback:
                self._progress_callback(repair_id, "completed")
            return {
                "success": True,
                "repair_id": repair_id,
                "name": repair.name,
                "output": output,
                "expected_outcome": repair.expected_outcome,
            }
        except Exception as exc:
            action.status = "failed"
            action.output = str(exc)
            session.commit()
            logger.error("Repair %s failed: %s", repair_id, exc)
            if self._progress_callback:
                self._progress_callback(repair_id, "failed")
            return {"success": False, "repair_id": repair_id, "error": str(exc)}

    def _run_repair(self, repair: RepairDefinition) -> str:
        if repair.powershell:
            result = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", repair.powershell],
                capture_output=True, text=True, timeout=600,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            return result.stdout + result.stderr
        elif repair.command:
            result = subprocess.run(
                repair.command,
                capture_output=True, text=True, timeout=600,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            return result.stdout + result.stderr
        return "No command configured"

    def get_categories(self) -> list[str]:
        return sorted(set(r.category for r in REPAIR_CATALOG))
