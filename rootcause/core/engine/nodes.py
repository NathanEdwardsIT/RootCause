"""Node-based troubleshooting workflow definitions and registry."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class NodeType(Enum):
    QUESTION = "question"
    EVIDENCE = "evidence"
    ANALYSIS = "analysis"
    CONCLUSION = "conclusion"
    ACTION = "action"


@dataclass
class WorkflowNode:
    """A single node in a troubleshooting workflow graph."""

    id: str
    node_type: NodeType
    title: str
    description: str = ""
    question: str = ""
    options: list[dict] = field(default_factory=list)
    evidence_keys: list[str] = field(default_factory=list)
    analyzer: Optional[str] = None
    next_nodes: dict[str, str] = field(default_factory=dict)
    default_next: Optional[str] = None
    root_cause: str = ""
    confidence_weight: float = 0.0
    resolutions: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)


@dataclass
class WorkflowDefinition:
    """Complete workflow for a category/subcategory."""

    id: str
    category: str
    subcategory: str
    title: str
    description: str
    entry_node: str
    nodes: dict[str, WorkflowNode] = field(default_factory=dict)
    symptoms: list[str] = field(default_factory=list)


WORKFLOW_REGISTRY: dict[str, WorkflowDefinition] = {}


def _register_all() -> None:
    from rootcause.core.engine.workflows_catalog import build_all_workflows
    for wf in build_all_workflows():
        WORKFLOW_REGISTRY[wf.id] = wf


_register_all()


def get_workflows_for_category(category: str) -> list[WorkflowDefinition]:
    return [wf for wf in WORKFLOW_REGISTRY.values() if wf.category == category]


def get_all_workflows() -> list[WorkflowDefinition]:
    return list(WORKFLOW_REGISTRY.values())


def get_workflow(workflow_id: str) -> WorkflowDefinition | None:
    return WORKFLOW_REGISTRY.get(workflow_id)
