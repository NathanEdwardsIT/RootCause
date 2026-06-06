"""Main diagnostic workflow engine."""

from __future__ import annotations

import logging
from typing import Any, Optional

from rootcause.core.engine.nodes import (
    WorkflowDefinition, NodeType, get_workflows_for_category,
    get_all_workflows, WORKFLOW_REGISTRY, get_workflow,
)
from rootcause.core.engine.workflow import WorkflowExecutor
from rootcause.core.analysis.evidence import EvidenceAnalyzer
from rootcause.database.session import get_session
from rootcause.database.repositories import DiagnosticRepository

logger = logging.getLogger(__name__)

_MAX_AUTO_STEPS = 25


class DiagnosticEngine:
    """Orchestrates diagnostic workflows with evidence collection and analysis."""

    def __init__(self) -> None:
        self._active_executors: dict[str, WorkflowExecutor] = {}
        self._analyzer = EvidenceAnalyzer()

    def list_workflows(self, category: str | None = None) -> list[WorkflowDefinition]:
        if category:
            return get_workflows_for_category(category)
        return get_all_workflows()

    def start_workflow(self, workflow_id: str) -> WorkflowExecutor:
        if workflow_id not in WORKFLOW_REGISTRY:
            raise ValueError(f"Unknown workflow: {workflow_id}")

        definition = WORKFLOW_REGISTRY[workflow_id]
        executor = WorkflowExecutor(definition)

        session = get_session()
        repo = DiagnosticRepository(session)
        ds = repo.create_session(definition.category, definition.subcategory)
        executor.state.session_id = ds.id

        self._active_executors[workflow_id] = executor
        logger.info("Started workflow %s (session %s)", workflow_id, ds.id)
        return executor

    def start_workflow_by_subcategory(self, category: str, subcategory: str) -> WorkflowExecutor:
        from rootcause.core.engine.workflow_builder import subcategory_to_id
        workflow_id = subcategory_to_id(category, subcategory)
        return self.start_workflow(workflow_id)

    def get_executor(self, workflow_id: str) -> Optional[WorkflowExecutor]:
        return self._active_executors.get(workflow_id)

    def process_node(self, workflow_id: str, snapshot: dict,
                     answer: str | None = None) -> dict[str, Any]:
        executor = self._active_executors.get(workflow_id)
        if not executor:
            raise ValueError(f"No active workflow: {workflow_id}")

        if answer and executor.current_node.node_type == NodeType.QUESTION:
            executor.answer(answer)

        for _ in range(_MAX_AUTO_STEPS):
            node = executor.current_node

            if node.node_type == NodeType.EVIDENCE:
                evidence = self._analyzer.collect_evidence(snapshot, node.evidence_keys)
                executor.inject_evidence(evidence)
                self._run_evidence_analysis(executor, evidence)
                executor.advance()
                continue

            if node.node_type == NodeType.ANALYSIS and node.analyzer:
                result = self._analyzer.analyze(node.analyzer, snapshot, executor.state.evidence)
                executor.set_analysis_result(
                    result.get("root_cause", node.root_cause),
                    result.get("confidence", node.confidence_weight),
                    result.get("resolutions") or node.resolutions,
                )
                for finding in result.get("findings", []):
                    executor.add_finding(**finding)
                executor.advance()
                continue

            if node.node_type == NodeType.CONCLUSION:
                if not executor.state.root_cause:
                    executor.state.root_cause = node.root_cause
                if not executor.state.resolutions:
                    executor.state.resolutions = node.resolutions
                if not executor.state.confidence:
                    executor.state.confidence = node.confidence_weight
                if node.default_next:
                    executor.advance()
                    continue
                executor.state.completed = True
                break

            if node.node_type == NodeType.ACTION:
                executor.state.completed = True
                break

            # QUESTION or unhandled — wait for user input
            break

        if executor.state.completed:
            self._persist_session(executor)

        return self._build_response(executor)

    def _run_evidence_analysis(self, executor: WorkflowExecutor, evidence: dict) -> None:
        for key, value in evidence.items():
            if isinstance(value, dict) and value.get("issues"):
                for issue in value["issues"]:
                    executor.add_finding(
                        title=issue.get("title", "Issue detected"),
                        description=issue.get("description", ""),
                        severity=issue.get("severity", "warning"),
                        confidence=issue.get("confidence", 0.5),
                    )

    def _persist_session(self, executor: WorkflowExecutor) -> None:
        if not executor.state.session_id:
            return
        session = get_session()
        repo = DiagnosticRepository(session)
        from rootcause.database.models import DiagnosticSession
        ds = session.get(DiagnosticSession, executor.state.session_id)
        if ds:
            repo.update_session(
                ds,
                status="completed",
                confidence_score=executor.state.confidence,
                root_cause=executor.state.root_cause,
                evidence=executor.state.evidence,
                resolutions=executor.state.resolutions,
                workflow_path=executor.state.path,
            )

    def _build_response(self, executor: WorkflowExecutor) -> dict[str, Any]:
        node = executor.current_node
        repair_ids = []
        if node.node_type == NodeType.ACTION:
            repair_ids = node.resolutions  # repair IDs stored here

        return {
            "workflow_id": executor.state.workflow_id,
            "session_id": executor.state.session_id,
            "node_id": node.id,
            "node_type": node.node_type.value,
            "title": node.title,
            "description": node.description,
            "question": node.question,
            "options": node.options,
            "findings": executor.state.findings,
            "evidence": executor.state.evidence,
            "confidence": executor.state.confidence,
            "root_cause": executor.state.root_cause,
            "resolutions": executor.state.resolutions,
            "repair_ids": repair_ids,
            "completed": executor.state.completed,
            "path": executor.state.path,
        }

    def run_quick_scan(self, snapshot: dict) -> list[dict]:
        """Run automated analysis across all categories without user interaction."""
        findings = []
        analyzers = [
            "performance", "storage", "security", "network", "stability",
            "thermal_overheating", "high_cpu", "high_memory",
        ]
        for analyzer_name in analyzers:
            result = self._analyzer.analyze(analyzer_name, snapshot, {})
            for finding in result.get("findings", []):
                findings.append(finding)
            if result.get("root_cause") and result.get("confidence", 0) > 0.4:
                findings.append({
                    "title": result["root_cause"],
                    "description": "; ".join(result.get("resolutions", [])),
                    "severity": "warning" if result.get("confidence", 0) > 0.5 else "info",
                    "confidence": result.get("confidence", 0),
                    "category": analyzer_name,
                })
        findings.sort(key=lambda f: f.get("confidence", 0), reverse=True)
        return findings
