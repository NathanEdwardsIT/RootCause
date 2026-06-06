"""Windows Event Log collector."""

from __future__ import annotations

import subprocess
from collections import Counter
from datetime import datetime, timedelta
from typing import Any

from rootcause.collectors.base import BaseCollector


class EventLogCollector(BaseCollector):
    name = "events"

    def collect(self) -> dict[str, Any]:
        return {
            "system": self._collect_log("System"),
            "application": self._collect_log("Application"),
            "summary": self._build_summary(),
        }

    def _collect_log(self, log_name: str, max_events: int = 100) -> dict:
        events = []
        try:
            result = subprocess.run(
                [
                    "powershell", "-NoProfile", "-Command",
                    f"Get-WinEvent -LogName {log_name} -MaxEvents {max_events} "
                    "| Select-Object TimeCreated, Id, LevelDisplayName, ProviderName, Message "
                    "| ConvertTo-Json -Compress",
                ],
                capture_output=True, text=True, timeout=30,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            if result.stdout.strip():
                import json
                data = json.loads(result.stdout)
                if isinstance(data, dict):
                    data = [data]
                for ev in data:
                    msg = ev.get("Message", "") or ""
                    events.append({
                        "time": ev.get("TimeCreated", ""),
                        "id": ev.get("Id"),
                        "level": ev.get("LevelDisplayName", "Information"),
                        "provider": ev.get("ProviderName", ""),
                        "message": msg[:300],
                    })
        except Exception as exc:
            return {"events": [], "error": str(exc)}

        levels = Counter(e["level"] for e in events)
        providers = Counter(e["provider"] for e in events if e["provider"])
        return {
            "events": events,
            "total_collected": len(events),
            "level_counts": dict(levels),
            "top_providers": dict(providers.most_common(10)),
        }

    def _build_summary(self) -> dict:
        return {
            "collection_time": datetime.now().isoformat(),
            "lookback_hours": 24,
        }
