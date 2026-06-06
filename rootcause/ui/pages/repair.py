"""Software Repair Center page."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QListWidget,
    QTextEdit, QCheckBox,
)

from rootcause.ui.pages.base_page import BasePage
from rootcause.ui.widgets.cards import Card, StatusBadge
from rootcause.ui.widgets.repair_progress import RepairProgress
from rootcause.ui.theme import Colors
from rootcause.ui.workers import RepairWorker
from rootcause.ui.dialogs.repair_confirm import confirm_repair


class RepairPage(BasePage):
    def __init__(self, app_controller, parent=None) -> None:
        super().__init__(app_controller, parent)
        self._worker: RepairWorker | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        self.add_page_header(
            "Software Repair Center",
            "Multi-step repair suites with restore points, logging, and live progress",
        )

        content = QHBoxLayout()
        content.setSpacing(16)

        cat_card = Card("Categories")
        cat_card.setFixedWidth(200)
        self._cat_list = QListWidget()
        self._cat_list.setStyleSheet("border: none; background: transparent;")
        self._cat_list.addItem("All Repairs")
        for cat in self.app.repair_engine.get_categories():
            self._cat_list.addItem(cat)
        self._cat_list.currentRowChanged.connect(self._on_category_changed)
        cat_card.add_widget(self._cat_list)
        content.addWidget(cat_card)

        list_card = Card("Repair Suites")
        list_card.setFixedWidth(300)
        self._repair_layout = QVBoxLayout()
        list_card.add_layout(self._repair_layout)
        content.addWidget(list_card)

        self._detail_card = Card("Suite Details")
        self._detail_layout = QVBoxLayout()

        self._detail_title = QLabel("")
        self._detail_title.setStyleSheet(
            f"font-size: 16px; font-weight: 600; color: {Colors.TEXT_PRIMARY};"
        )
        self._detail_layout.addWidget(self._detail_title)

        self._detail_desc = QLabel("")
        self._detail_desc.setWordWrap(True)
        self._detail_desc.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 13px;")
        self._detail_layout.addWidget(self._detail_desc)

        self._risk_badge_layout = QHBoxLayout()
        self._detail_layout.addLayout(self._risk_badge_layout)

        self._steps_label = QLabel("")
        self._steps_label.setWordWrap(True)
        self._steps_label.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; font-size: 12px;")
        self._detail_layout.addWidget(self._steps_label)

        self._prereq_label = QLabel("")
        self._prereq_label.setWordWrap(True)
        self._prereq_label.setStyleSheet(f"color: {Colors.WARNING}; font-size: 11px;")
        self._detail_layout.addWidget(self._prereq_label)

        self._restore_check = QCheckBox("Create system restore point before repair")
        self._restore_check.setChecked(True)
        self._restore_check.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; font-size: 12px;")
        self._detail_layout.addWidget(self._restore_check)

        self._execute_btn = QPushButton("Run Repair Suite")
        self._execute_btn.setObjectName("primary")
        self._execute_btn.clicked.connect(self._execute_repair)
        self._execute_btn.hide()
        self._detail_layout.addWidget(self._execute_btn)

        self._progress = RepairProgress()
        self._progress.hide()
        self._detail_layout.addWidget(self._progress)

        self._output = QTextEdit()
        self._output.setReadOnly(True)
        self._output.setMinimumHeight(220)
        self._output.setStyleSheet(f"""
            QTextEdit {{
                background-color: {Colors.BG_TERTIARY};
                border: none;
                border-radius: 8px;
                font-family: Consolas, monospace;
                font-size: 11px;
                color: {Colors.TEXT_SECONDARY};
            }}
        """)
        self._output.hide()
        self._detail_layout.addWidget(self._output)

        self._detail_card.add_layout(self._detail_layout)
        content.addWidget(self._detail_card, 1)

        self._layout.addLayout(content)
        self._selected_repair_id: str | None = None
        self._populate_repairs()

    def launch_suite(self, repair_id: str) -> None:
        """Open and select a repair suite (called from Troubleshooting Center)."""
        repair = self.app.repair_engine.get_repair(repair_id)
        if repair:
            for i in range(self._cat_list.count()):
                if self._cat_list.item(i).text() == repair.category:
                    self._cat_list.setCurrentRow(i)
                    break
        self._show_repair(repair_id)

    def _on_category_changed(self, row: int) -> None:
        category = None if row == 0 else self._cat_list.item(row).text()
        self._populate_repairs(category)

    def _populate_repairs(self, category: str | None = None) -> None:
        while self._repair_layout.count():
            item = self._repair_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        repairs = self.app.repair_engine.list_repairs(category)
        for repair in repairs:
            btn = QPushButton(f"{repair.name}\n{repair.step_count} steps · {repair.estimated_time}")
            btn.setStyleSheet(f"""
                QPushButton {{
                    text-align: left;
                    padding: 12px;
                    background-color: {Colors.BG_TERTIARY};
                    border: none;
                    border-radius: 8px;
                    font-size: 12px;
                    color: {Colors.TEXT_PRIMARY};
                }}
                QPushButton:hover {{
                    background-color: {Colors.BG_HOVER};
                }}
            """)
            btn.clicked.connect(lambda checked, rid=repair.id: self._show_repair(rid))
            self._repair_layout.addWidget(btn)

    def _show_repair(self, repair_id: str) -> None:
        repair = self.app.repair_engine.get_repair(repair_id)
        if not repair:
            return
        self._selected_repair_id = repair_id
        self._detail_title.setText(repair.name)
        self._detail_desc.setText(repair.description)

        while self._risk_badge_layout.count():
            item = self._risk_badge_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        risk_map = {"Low": "success", "Medium": "warning", "High": "error", "Critical": "error"}
        self._risk_badge_layout.addWidget(
            StatusBadge(f"Risk: {repair.risk_level}", risk_map.get(repair.risk_level, "neutral"))
        )
        self._risk_badge_layout.addWidget(StatusBadge(f"{repair.step_count} steps", "info"))
        self._risk_badge_layout.addWidget(StatusBadge(repair.estimated_time, "neutral"))
        self._risk_badge_layout.addStretch()

        steps_html = "<b>Procedure:</b><br>" + "<br>".join(
            f"{i + 1}. {s.name} — <span style='color:#a1a1aa'>{s.description}</span>"
            for i, s in enumerate(repair.steps)
        )
        self._steps_label.setText(steps_html)

        if repair.prerequisites:
            self._prereq_label.setText(
                "<b>Before you start:</b><br>• " + "<br>• ".join(repair.prerequisites)
            )
            self._prereq_label.show()
        else:
            self._prereq_label.hide()

        self._restore_check.setChecked(repair.create_restore_point)
        self._restore_check.setEnabled(repair.create_restore_point)
        self._execute_btn.show()
        self._progress.hide()
        self._output.hide()

    def _execute_repair(self) -> None:
        if not self._selected_repair_id:
            return
        repair = self.app.repair_engine.get_repair(self._selected_repair_id)
        if not repair or not confirm_repair(self, repair):
            return

        self._execute_btn.setEnabled(False)
        self._execute_btn.setText("Running suite...")
        self._progress.show()
        self._progress.reset()
        self._output.show()
        self._output.clear()

        create_rp = self._restore_check.isChecked() if repair.create_restore_point else False
        self._worker = RepairWorker(
            self.app.repair_engine,
            self._selected_repair_id,
            create_restore_point=create_rp,
        )
        self._worker.progress.connect(self._on_progress)
        self._worker.finished.connect(self._on_repair_complete)
        self._worker.start()

    def _on_progress(self, payload: dict) -> None:
        self._progress.update_progress(payload)
        if payload.get("log_line"):
            self._output.append(payload["log_line"])

    def _on_repair_complete(self, result: dict) -> None:
        self._execute_btn.setEnabled(True)
        self._execute_btn.setText("Run Repair Suite")
        self._progress.update_progress(result)

        if result.get("success"):
            notes = result.get("post_repair_notes") or []
            summary = (
                f"\n=== COMPLETED ===\n"
                f"Steps: {result.get('steps_completed', 0)}/{result.get('steps_total', 0)}\n"
                f"Log: {result.get('log_path', 'N/A')}\n"
            )
            if notes:
                summary += "Next steps:\n" + "\n".join(f"  • {n}" for n in notes)
            self._output.append(summary)
        else:
            self._output.append(f"\n=== FAILED ===\n{result.get('error', 'Unknown error')}")
