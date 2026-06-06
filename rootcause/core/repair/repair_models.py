"""Repair suite data models."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class RepairStep:
    """Single step within a repair suite."""

    id: str
    name: str
    description: str
    step_type: str = "command"  # command | powershell | restore_point | verification | log_only
    command: list[str] | None = None
    powershell: str | None = None
    weight: int = 1
    optional: bool = False
    timeout: int = 600
    verify_powershell: str | None = None


@dataclass
class RepairSuite:
    """Multi-step repair procedure with logging and safety controls."""

    id: str
    name: str
    description: str
    category: str
    risk_level: str
    expected_outcome: str
    steps: list[RepairStep]
    requires_admin: bool = True
    estimated_time: str = "5-30 minutes"
    create_restore_point: bool = True
    prerequisites: list[str] = field(default_factory=list)
    post_repair_notes: list[str] = field(default_factory=list)
    troubleshooting_tags: list[str] = field(default_factory=list)

    @property
    def step_count(self) -> int:
        return len(self.steps)

    @property
    def total_weight(self) -> int:
        return sum(s.weight for s in self.steps) or 1

    # Backward compatibility with legacy single-command repairs
    @property
    def command(self) -> list[str] | None:
        for step in self.steps:
            if step.command and step.step_type == "command":
                return step.command
        return None

    @property
    def powershell(self) -> str | None:
        for step in self.steps:
            if step.powershell and step.step_type == "powershell":
                return step.powershell
        return None
