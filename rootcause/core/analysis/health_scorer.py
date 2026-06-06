"""Weighted system health scoring engine."""

from __future__ import annotations

from typing import Any

from rootcause.config import HEALTH_WEIGHTS


class HealthScorer:
    """Calculates a 0-100 health score from system snapshot data."""

    def calculate(self, snapshot: dict[str, Any]) -> dict[str, Any]:
        scores = {
            "performance": self._score_performance(snapshot),
            "storage": self._score_storage(snapshot),
            "security": self._score_security(snapshot),
            "stability": self._score_stability(snapshot),
            "updates": self._score_updates(snapshot),
            "drivers": self._score_drivers(snapshot),
            "thermals": self._score_thermals(snapshot),
        }

        overall = sum(
            scores[key] * HEALTH_WEIGHTS[key]
            for key in HEALTH_WEIGHTS
        )
        overall = round(min(100, max(0, overall)), 1)

        grade = self._grade(overall)
        issues = self._collect_issues(snapshot, scores)

        return {
            "overall": overall,
            "grade": grade,
            "breakdown": scores,
            "weights": HEALTH_WEIGHTS,
            "issues": issues,
        }

    def _score_performance(self, snapshot: dict) -> float:
        score = 100.0
        sys = snapshot.get("system", {})
        cpu = sys.get("cpu", {})
        mem = sys.get("memory", {})

        cpu_usage = cpu.get("usage_percent", 0)
        if cpu_usage > 90:
            score -= 40
        elif cpu_usage > 70:
            score -= 20
        elif cpu_usage > 50:
            score -= 10

        mem_usage = mem.get("used_percent", 0)
        if mem_usage > 90:
            score -= 35
        elif mem_usage > 80:
            score -= 20
        elif mem_usage > 70:
            score -= 10

        startup = sys.get("startup", [])
        if isinstance(startup, list) and len(startup) > 20:
            score -= 15
        elif isinstance(startup, list) and len(startup) > 12:
            score -= 8

        return max(0, score)

    def _score_storage(self, snapshot: dict) -> float:
        score = 100.0
        disks = snapshot.get("hardware", {}).get("disks", [])
        for disk in disks:
            used = disk.get("used_percent", 0)
            if used > 95:
                score -= 40
            elif used > 90:
                score -= 25
            elif used > 80:
                score -= 10
        return max(0, score)

    def _score_security(self, snapshot: dict) -> float:
        score = 100.0
        sw = snapshot.get("software", {})
        sec = sw.get("security", {})
        fw = sw.get("firewall", {})

        if sec.get("defender_enabled") is False:
            score -= 40
        if sec.get("realtime_protection") is False:
            score -= 30
        for profile, enabled in fw.items():
            if enabled is False:
                score -= 15
        return max(0, score)

    def _score_stability(self, snapshot: dict) -> float:
        score = 100.0
        events = snapshot.get("events", {})
        for log_key in ("system", "application"):
            log = events.get(log_key, {})
            levels = log.get("level_counts", {})
            critical = levels.get("Critical", 0)
            errors = levels.get("Error", 0)
            score -= min(50, critical * 5 + errors * 2)
        return max(0, score)

    def _score_updates(self, snapshot: dict) -> float:
        score = 100.0
        updates = snapshot.get("software", {}).get("windows_update", {})
        pending = updates.get("pending_updates", 0)
        if pending > 10:
            score -= 30
        elif pending > 5:
            score -= 15
        elif pending > 0:
            score -= 5
        if updates.get("status") == "unknown":
            score -= 10
        return max(0, score)

    def _score_drivers(self, snapshot: dict) -> float:
        score = 100.0
        drivers = snapshot.get("hardware", {}).get("drivers", [])
        if isinstance(drivers, list):
            stopped = sum(1 for d in drivers if d.get("state", "").upper() == "STOPPED")
            if stopped > 5:
                score -= 25
            elif stopped > 2:
                score -= 10
        return max(0, score)

    def _score_thermals(self, snapshot: dict) -> float:
        score = 100.0
        temps = snapshot.get("hardware", {}).get("temperatures", {})
        for sensor, readings in temps.items():
            if isinstance(readings, list):
                for reading in readings:
                    current = reading.get("current", 0)
                    if current > 90:
                        score -= 30
                    elif current > 80:
                        score -= 15
                    elif current > 70:
                        score -= 5
        if not temps:
            score = 85.0
        return max(0, score)

    def _grade(self, score: float) -> str:
        if score >= 90:
            return "Excellent"
        elif score >= 75:
            return "Good"
        elif score >= 60:
            return "Fair"
        elif score >= 40:
            return "Poor"
        return "Critical"

    def _collect_issues(self, snapshot: dict, scores: dict) -> list[dict]:
        issues = []
        for category, score in scores.items():
            if score < 70:
                issues.append({
                    "category": category,
                    "score": score,
                    "severity": "critical" if score < 40 else "warning" if score < 60 else "info",
                    "message": f"{category.replace('_', ' ').title()} score is {score:.0f}/100",
                })
        return issues
