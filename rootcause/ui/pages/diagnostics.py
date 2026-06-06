"""Diagnostics page - guided diagnostic workflows."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel,
    QListWidget, QListWidgetItem,
)
from PyQt6.QtCore import QThread, pyqtSignal

from rootcause.config import ISSUE_CATEGORIES
from rootcause.ui.pages.base_page import BasePage
from rootcause.ui.widgets.cards import Card, StatusBadge, WorkflowTile
from rootcause.ui.widgets.progress import DiagnosticProgress
from rootcause.ui.theme import Colors
from rootcause.ui.workers import RepairWorker
from rootcause.ui.dialogs.repair_confirm import confirm_repair


class DiagnosticWorker(QThread):
    finished = pyqtSignal(dict)

    def __init__(self, app_controller, workflow_id: str) -> None:
        super().__init__()
        self.app = app_controller
        self.workflow_id = workflow_id

    def run(self) -> None:
        self.app.diagnostic_engine.start_workflow(self.workflow_id)
        if not self.app._cached_snapshot:
            self.app.run_full_collection()
        result = self.app.diagnostic_engine.process_node(
            self.workflow_id, self.app.snapshot
        )
        self.finished.emit(result)


class DiagnosticsPage(BasePage):
    def __init__(self, app_controller, parent=None) -> None:
        super().__init__(app_controller, parent)
        self._active_workflow_id: str | None = None
        self._worker: DiagnosticWorker | None = None
        self._repair_worker: RepairWorker | None = None
        self._pending_subcategory: str | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        self.add_page_header("Diagnostics", "Automated evidence-based troubleshooting for every issue type")

        content = QHBoxLayout()
        content.setSpacing(16)

        cat_card = Card("Categories", variant="elevated")
        cat_card.setFixedWidth(272)
        self._category_list = QListWidget()
        self._category_list.setStyleSheet("border: none; background: transparent;")
        for cat in ISSUE_CATEGORIES:
            self._category_list.addItem(QListWidgetItem(cat))
        self._category_list.currentRowChanged.connect(self._on_category_selected)
        cat_card.add_widget(self._category_list)
        content.addWidget(cat_card)

        right = QVBoxLayout()

        self._workflow_list_card = Card("Workflows", variant="elevated")
        self._workflow_layout = QVBoxLayout()
        self._workflow_list_card.add_layout(self._workflow_layout)
        right.addWidget(self._workflow_list_card)

        self._diagnostic_card = Card("Live Session", variant="accent")
        self._diagnostic_card.hide()
        self._diag_layout = QVBoxLayout()

        self._diag_title = QLabel("")
        self._diag_title.setStyleSheet(f"font-size: 16px; font-weight: 600; color: {Colors.TEXT_PRIMARY};")
        self._diag_layout.addWidget(self._diag_title)

        self._diag_progress = DiagnosticProgress()
        self._diag_layout.addWidget(self._diag_progress)

        self._status_label = QLabel("")
        self._status_label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 12px;")
        self._diag_layout.addWidget(self._status_label)

        self._diag_description = QLabel("")
        self._diag_description.setWordWrap(True)
        self._diag_description.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 13px;")
        self._diag_layout.addWidget(self._diag_description)

        self._question_label = QLabel("")
        self._question_label.setWordWrap(True)
        self._question_label.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; font-size: 14px; font-weight: 500;")
        self._diag_layout.addWidget(self._question_label)

        self._options_layout = QVBoxLayout()
        self._diag_layout.addLayout(self._options_layout)

        self._findings_layout = QVBoxLayout()
        self._diag_layout.addLayout(self._findings_layout)

        self._conclusion_layout = QVBoxLayout()
        self._diag_layout.addLayout(self._conclusion_layout)

        self._repair_layout = QVBoxLayout()
        self._diag_layout.addLayout(self._repair_layout)

        self._continue_btn = QPushButton("Continue")
        self._continue_btn.setObjectName("primary")
        self._continue_btn.clicked.connect(self._on_continue)
        self._continue_btn.hide()
        self._diag_layout.addWidget(self._continue_btn)

        self._diagnostic_card.add_layout(self._diag_layout)
        right.addWidget(self._diagnostic_card)
        right.addStretch()

        right_widget = QWidget()
        right_widget.setLayout(right)
        content.addWidget(right_widget, 1)

        self._layout.addLayout(content)

    def launch_workflow(self, category: str, subcategory: str) -> None:
        """Called from Troubleshooting Center to start a specific workflow."""
        from rootcause.core.engine.workflow_builder import subcategory_to_id
        for i, cat in enumerate(ISSUE_CATEGORIES):
            if cat == category:
                self._category_list.setCurrentRow(i)
                break
        wf_id = subcategory_to_id(category, subcategory)
        self._start_workflow(wf_id)

    def _on_category_selected(self, row: int) -> None:
        if row < 0:
            return
        category = ISSUE_CATEGORIES[row]
        while self._workflow_layout.count():
            item = self._workflow_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        workflows = self.app.diagnostic_engine.list_workflows(category)
        for wf in workflows:
            btn = WorkflowTile(wf.title, wf.subcategory)
            btn.clicked.connect(lambda checked, wid=wf.id: self._start_workflow(wid))
            self._workflow_layout.addWidget(btn)

    def _start_workflow(self, workflow_id: str) -> None:
        self._active_workflow_id = workflow_id
        self._diagnostic_card.show()
        self._status_label.setText("Running automated diagnosis...")
        self._clear_layout(self._conclusion_layout)
        self._clear_layout(self._repair_layout)
        self._clear_layout(self._findings_layout)

        self._worker = DiagnosticWorker(self.app, workflow_id)
        self._worker.finished.connect(self._on_diagnostic_complete)
        self._worker.start()

    def _on_diagnostic_complete(self, result: dict) -> None:
        self._status_label.setText("Diagnosis complete" if result.get("completed") else "Awaiting input...")
        self._render_diagnostic_state(result)

    def _on_continue(self) -> None:
        if not self._active_workflow_id:
            return
        result = self.app.diagnostic_engine.process_node(
            self._active_workflow_id, self.app.snapshot
        )
        self._render_diagnostic_state(result)

    def _render_diagnostic_state(self, result: dict) -> None:
        self._diag_title.setText(result.get("title", ""))
        self._diag_description.setText(result.get("description", ""))

        self._clear_layout(self._options_layout)
        self._clear_layout(self._findings_layout)
        self._clear_layout(self._conclusion_layout)
        self._clear_layout(self._repair_layout)

        node_type = result.get("node_type", "")
        self._question_label.setText(result.get("question", "") if node_type == "question" else "")
        self._continue_btn.hide()

        if node_type == "question" and result.get("options"):
            for opt in result["options"]:
                btn = QPushButton(opt["label"])
                btn.setObjectName("primary")
                btn.clicked.connect(lambda checked, oid=opt["id"]: self._answer(oid))
                self._options_layout.addWidget(btn)
        elif node_type in ("evidence", "analysis"):
            self._continue_btn.show()
            self._continue_btn.setText("Continue Analysis")

        for finding in result.get("findings", []):
            row = QHBoxLayout()
            badge = StatusBadge(finding.get("severity", "info").upper(), finding.get("severity", "info"))
            row.addWidget(badge)
            text = finding.get("title", "")
            if finding.get("description"):
                text += f": {finding['description']}"
            label = QLabel(text)
            label.setWordWrap(True)
            label.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; font-size: 12px;")
            row.addWidget(label, 1)
            w = QWidget()
            w.setLayout(row)
            self._findings_layout.addWidget(w)

        if result.get("root_cause") and result.get("completed"):
            conf = result.get("confidence", 0)
            cause_label = QLabel(f"<b>Root Cause:</b> {result.get('root_cause', 'Unknown')}")
            cause_label.setWordWrap(True)
            cause_label.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; font-size: 13px;")
            self._conclusion_layout.addWidget(cause_label)
            self._conclusion_layout.addWidget(StatusBadge(
                f"Confidence: {conf:.0%}", "success" if conf > 0.7 else "warning"
            ))

            res_title = QLabel("<b>Recommended Resolutions:</b>")
            res_title.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 12px; margin-top: 8px;")
            self._conclusion_layout.addWidget(res_title)
            for res in result.get("resolutions", []):
                if res and not res.startswith("repair:"):
                    self._conclusion_layout.addWidget(QLabel(f"  • {res}"))

        repair_ids = result.get("repair_ids", [])
        if repair_ids and result.get("completed"):
            repair_title = QLabel("<b>Comprehensive Repair Suites Available:</b>")
            repair_title.setStyleSheet(f"color: {Colors.ACCENT}; font-size: 12px; margin-top: 8px;")
            self._repair_layout.addWidget(repair_title)
            for rid in repair_ids:
                repair = self.app.repair_engine.get_repair(rid)
                if repair:
                    btn = QPushButton(
                        f"Run: {repair.name} ({repair.step_count} steps, {repair.risk_level} risk)"
                    )
                    btn.clicked.connect(lambda checked, r=rid: self._run_repair(r))
                    self._repair_layout.addWidget(btn)
                    detail = QLabel(repair.description[:200] + "...")
                    detail.setWordWrap(True)
                    detail.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 10px; margin-left: 8px;")
                    self._repair_layout.addWidget(detail)

    def _run_repair(self, repair_id: str) -> None:
        repair = self.app.repair_engine.get_repair(repair_id)
        if not repair or not confirm_repair(self, repair):
            return
        self._status_label.setText(f"Running repair suite: {repair.name}...")
        self._status_label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 12px;")
        self._repair_worker = RepairWorker(self.app.repair_engine, repair_id)
        self._repair_worker.progress.connect(self._on_repair_progress)
        self._repair_worker.finished.connect(self._on_repair_done)
        self._repair_worker.start()

    def _on_repair_progress(self, payload: dict) -> None:
        pct = payload.get("percent", 0)
        msg = payload.get("message") or payload.get("step_name") or ""
        if msg:
            self._status_label.setText(f"[{pct}%] {msg}")

    def _on_repair_done(self, result: dict) -> None:
        if result.get("success"):
            self._status_label.setText(
                f"Repair suite completed: {result.get('name', '')} "
                f"({result.get('steps_completed', 0)}/{result.get('steps_total', 0)} steps)"
            )
            self._status_label.setStyleSheet(f"color: {Colors.SUCCESS}; font-size: 12px;")
        else:
            self._status_label.setText(f"Repair failed: {result.get('error', 'Unknown')}")
            self._status_label.setStyleSheet(f"color: {Colors.ERROR}; font-size: 12px;")

    def _answer(self, option_id: str) -> None:
        if not self._active_workflow_id:
            return
        result = self.app.diagnostic_engine.process_node(
            self._active_workflow_id, self.app.snapshot, answer=option_id
        )
        self._render_diagnostic_state(result)

    def _clear_layout(self, layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
