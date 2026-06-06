"""Factory for building standardized diagnostic workflows."""

from __future__ import annotations

from rootcause.core.engine.nodes import WorkflowDefinition, WorkflowNode, NodeType


def build_automated_workflow(
    workflow_id: str,
    category: str,
    subcategory: str,
    title: str,
    description: str,
    evidence_keys: list[str],
    analyzer: str,
    fallback_root_cause: str,
    fallback_confidence: float,
    resolutions: list[str],
    repair_ids: list[str] | None = None,
    symptoms: list[str] | None = None,
) -> WorkflowDefinition:
    """Build an evidence → analysis → conclusion workflow with optional repair actions."""
    nodes: dict[str, WorkflowNode] = {
        "collect": WorkflowNode(
            id="collect",
            node_type=NodeType.EVIDENCE,
            title=f"Collecting Evidence — {subcategory}",
            description=f"Scanning system data relevant to {subcategory.lower()}.",
            evidence_keys=evidence_keys,
            default_next="analyze",
        ),
        "analyze": WorkflowNode(
            id="analyze",
            node_type=NodeType.ANALYSIS,
            title=f"Analyzing — {subcategory}",
            description="Evaluating collected evidence to identify the root cause.",
            analyzer=analyzer,
            default_next="conclude",
        ),
        "conclude": WorkflowNode(
            id="conclude",
            node_type=NodeType.CONCLUSION,
            title=f"Diagnosis — {subcategory}",
            root_cause=fallback_root_cause,
            confidence_weight=fallback_confidence,
            resolutions=resolutions,
            default_next="repair" if repair_ids else None,
        ),
    }

    if repair_ids:
        nodes["repair"] = WorkflowNode(
            id="repair",
            node_type=NodeType.ACTION,
            title="Recommended Repairs",
            description="The following automated repairs may resolve this issue.",
            resolutions=repair_ids,
        )

    return WorkflowDefinition(
        id=workflow_id,
        category=category,
        subcategory=subcategory,
        title=title,
        description=description,
        entry_node="collect",
        nodes=nodes,
        symptoms=symptoms or [subcategory],
    )


def subcategory_to_id(category: str, subcategory: str) -> str:
    """Generate a stable workflow ID from category and subcategory."""
    cat_slug = category.lower().replace(" and ", "_").replace(" ", "_")
    sub_slug = subcategory.lower().replace("'", "").replace("/", "_").replace(" ", "_")
    return f"{cat_slug}__{sub_slug}"
