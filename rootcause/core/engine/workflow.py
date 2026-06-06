"""Workflow execution state machine."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

from rootcause.core.engine.nodes import WorkflowDefinition, WorkflowNode, NodeType


@dataclass
class WorkflowState:
    """Tracks progress through a diagnostic workflow."""

    workflow_id: str
    current_node_id: str
    path: list[str] = field(default_factory=list)
    answers: dict[str, str] = field(default_factory=dict)
    evidence: dict[str, Any] = field(default_factory=dict)
    findings: list[dict] = field(default_factory=list)
    confidence: float = 0.0
    root_cause: str = ""
    resolutions: list[str] = field(default_factory=list)
    completed: bool = False
    session_id: Optional[int] = None


class WorkflowExecutor:
    """Executes a node-based troubleshooting workflow."""

    def __init__(self, definition: WorkflowDefinition) -> None:
        self.definition = definition
        self.state = WorkflowState(
            workflow_id=definition.id,
            current_node_id=definition.entry_node,
        )

    @property
    def current_node(self) -> WorkflowNode:
        return self.definition.nodes[self.state.current_node_id]

    def answer(self, option_id: str) -> WorkflowNode:
        node = self.current_node
        self.state.answers[node.id] = option_id
        next_id = node.next_nodes.get(option_id, node.default_next)
        if next_id:
            self._advance(next_id)
        return self.current_node

    def advance(self) -> WorkflowNode:
        node = self.current_node
        if node.default_next:
            self._advance(node.default_next)
        elif node.node_type == NodeType.CONCLUSION:
            self.state.completed = True
        return self.current_node

    def _advance(self, node_id: str) -> None:
        self.state.path.append(self.state.current_node_id)
        self.state.current_node_id = node_id
        node = self.definition.nodes[node_id]
        if node.node_type == NodeType.CONCLUSION:
            if not self.state.root_cause:
                self.state.root_cause = node.root_cause
            if not self.state.resolutions:
                self.state.resolutions = node.resolutions
            if not self.state.confidence:
                self.state.confidence = node.confidence_weight
            if not node.default_next:
                self.state.completed = True
        elif node.node_type == NodeType.ACTION:
            if not node.default_next:
                self.state.completed = True

    def inject_evidence(self, evidence: dict[str, Any]) -> None:
        self.state.evidence.update(evidence)

    def add_finding(self, title: str, description: str, severity: str = "info",
                    confidence: float = 0.0) -> None:
        self.state.findings.append({
            "title": title,
            "description": description,
            "severity": severity,
            "confidence": confidence,
        })

    def set_analysis_result(self, root_cause: str, confidence: float,
                            resolutions: list[str] | None = None) -> None:
        self.state.root_cause = root_cause
        self.state.confidence = confidence
        if resolutions:
            self.state.resolutions = resolutions
