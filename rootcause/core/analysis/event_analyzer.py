"""Windows Event Log analysis engine."""

from __future__ import annotations

from collections import Counter
from typing import Any


class EventLogAnalyzer:
    """Analyzes collected event log data for patterns and issues."""

    CRITICAL_PROVIDERS = {
        "Microsoft-Windows-Kernel-Power",
        "Microsoft-Windows-WER-SystemErrorReporting",
        "disk",
        "Ntfs",
        "volmgr",
    }

    def analyze(self, events_data: dict[str, Any]) -> dict[str, Any]:
        system = events_data.get("system", {})
        application = events_data.get("application", {})

        system_events = system.get("events", [])
        app_events = application.get("events", [])

        return {
            "summary": self._build_summary(system, application),
            "critical_events": self._find_critical(system_events + app_events),
            "warnings": self._find_warnings(system_events + app_events),
            "repeated_failures": self._find_repeated(system_events + app_events),
            "top_errors": self._top_errors(system_events + app_events),
            "recommendations": self._generate_recommendations(system, application),
        }

    def _build_summary(self, system: dict, application: dict) -> dict:
        sys_levels = system.get("level_counts", {})
        app_levels = application.get("level_counts", {})
        return {
            "system_total": system.get("total_collected", 0),
            "application_total": application.get("total_collected", 0),
            "system_errors": sys_levels.get("Error", 0) + sys_levels.get("Critical", 0),
            "application_errors": app_levels.get("Error", 0) + app_levels.get("Critical", 0),
            "system_warnings": sys_levels.get("Warning", 0),
            "application_warnings": app_levels.get("Warning", 0),
        }

    def _find_critical(self, events: list[dict]) -> list[dict]:
        return [
            e for e in events
            if e.get("level") in ("Critical", "Error")
        ][:20]

    def _find_warnings(self, events: list[dict]) -> list[dict]:
        return [e for e in events if e.get("level") == "Warning"][:20]

    def _find_repeated(self, events: list[dict]) -> list[dict]:
        id_counts = Counter(
            (e.get("provider", ""), e.get("id"))
            for e in events
            if e.get("level") in ("Error", "Critical", "Warning")
        )
        repeated = []
        for (provider, event_id), count in id_counts.most_common(10):
            if count >= 3:
                repeated.append({
                    "provider": provider,
                    "event_id": event_id,
                    "count": count,
                    "severity": "warning" if count < 5 else "critical",
                })
        return repeated

    def _top_errors(self, events: list[dict]) -> list[dict]:
        errors = [e for e in events if e.get("level") in ("Error", "Critical")]
        providers = Counter(e.get("provider", "Unknown") for e in errors)
        return [
            {"provider": p, "count": c}
            for p, c in providers.most_common(10)
        ]

    def _generate_recommendations(self, system: dict, application: dict) -> list[str]:
        recs = []
        sys_levels = system.get("level_counts", {})
        if sys_levels.get("Critical", 0) > 0:
            recs.append("Critical system events detected - investigate kernel and hardware issues")
        if sys_levels.get("Error", 0) > 10:
            recs.append("High error count in System log - run SFC and DISM scans")
        app_levels = application.get("level_counts", {})
        if app_levels.get("Error", 0) > 10:
            recs.append("Multiple application errors - check for failing or incompatible software")
        if not recs:
            recs.append("Event logs appear normal - no immediate action required")
        return recs
