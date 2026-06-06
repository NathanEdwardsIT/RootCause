"""Tests for HealthScorer."""

from rootcause.core.analysis.health_scorer import HealthScorer


def test_healthy_snapshot_scores_high():
    scorer = HealthScorer()
    snapshot = {
        "system": {
            "cpu": {"usage_percent": 20},
            "memory": {"used_percent": 40},
        },
        "hardware": {"disks": [{"used_percent": 50}]},
        "software": {
            "defender": {"enabled": True},
            "firewall": {"enabled": True},
        },
        "events": {"summary": {"system_errors": 0, "application_errors": 0}},
    }
    result = scorer.calculate(snapshot)
    assert result["overall"] >= 75
    assert result["grade"] in ("Excellent", "Good")


def test_high_cpu_lowers_score():
    scorer = HealthScorer()
    snapshot = {
        "system": {
            "cpu": {"usage_percent": 95},
            "memory": {"used_percent": 90},
        },
        "hardware": {"disks": [{"used_percent": 95}]},
        "software": {},
        "events": {"summary": {"system_errors": 20, "application_errors": 10}},
    }
    result = scorer.calculate(snapshot)
    assert result["overall"] < 90
    assert result["breakdown"]["performance"] < 50
    assert len(result["issues"]) > 0


def test_score_bounded_0_100():
    scorer = HealthScorer()
    result = scorer.calculate({})
    assert 0 <= result["overall"] <= 100
