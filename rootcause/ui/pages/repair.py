"""Software Repair Center page."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QListWidget,
    QListWidgetItem, QTextEdit, QFrame,
)
from PyQt6.QtCore import QThread, pyqtSignal

from rootcause.ui.pages.base_page import BasePage
from rootcause.ui.widgets.cards import Card, StatusBadge
from rootcause.ui.theme import Colors


class RepairWorker(QThread):
    finished = pyqtSignal(dict)

    def __init__(self, repair_engine, repair_id: str) -> None:
        super().__init__()
        self.engine = repair_engine
        self.repair_id = repair_id

    def run(self) -> None:
        result = self.engine.execute(self.repair_id)
        self.finished.emit(result)


class RepairPage(BasePage):
    def __init__(self, app_controller, parent=None) -> None:
        super().__init__(app_controller, parent)
        self._worker: RepairWorker | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        self.add_page_header(
            "Software Repair Center",
            "Guided repair workflows with risk assessment",
        )

        content = QHBoxLayout()
        content.setSpacing(16)

        # Category sidebar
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

        # Repair list
        list_card = Card("Available Repairs")
        list_card.setFixedWidth(300)
        self._repair_layout = QVBoxLayout()
        list_card.add_layout(self._repair_layout)
        content.addWidget(list_card)

        # Detail panel
        self._detail_card = Card("Repair Details")
        self._detail_layout = QVBoxLayout()

        self._detail_title = QLabel("")
        self._detail_title.setStyleSheet(f"font-size: 16px; font-weight: 600; color: {Colors.TEXT_PRIMARY};")
        self._detail_layout.addWidget(self._detail_title)

        self._detail_desc = QLabel("")
        self._detail_desc.setWordWrap(True)
        self._detail_desc.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 13px;")
        self._detail_layout.addWidget(self._detail_desc)

        self._risk_badge_layout = QHBoxLayout()
        self._detail_layout.addLayout(self._risk_badge_layout)

        self._outcome_label = QLabel("")
        self._outcome_label.setWordWrap(True)
        self._outcome_label.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; font-size: 12px;")
        self._detail_layout.addWidget(self._outcome_label)

        self._execute_btn = QPushButton("Execute Repair")
        self._execute_btn.setObjectName("primary")
        self._execute_btn.clicked.connect(self._execute_repair)
        self._execute_btn.hide()
        self._detail_layout.addWidget(self._execute_btn)

        self._output = QTextEdit()
        self._output.setReadOnly(True)
        self._output.setMaximumHeight(200)
        self._output.setStyleSheet(f"""
            QTextEdit {{
                background-color: {Colors.BG_TERTIARY};
                border: none;
                border-radius: 8px;
                font-family: Consolas, monospace;
                font-size: 11px;
            }}
        """)
        self._output.hide()
        self._detail_layout.addWidget(self._output)

        self._detail_card.add_layout(self._detail_layout)
        content.addWidget(self._detail_card, 1)

        self._layout.addLayout(content)
        self._selected_repair_id: str | None = None
        self._populate_repairs()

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
            btn = QPushButton(repair.name)
            btn.setStyleSheet(f"""
                QPushButton {{
                    text-align: left;
                    padding: 10px 12px;
                    background-color: {Colors.BG_TERTIARY};
                    border: none;
                    border-radius: 8px;
                    font-size: 12px;
                }}
                QPushButton:hover {{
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
        badge = StatusBadge(f"Risk: {repair.risk_level}", risk_map.get(repair.risk_level, "neutral"))
        self._risk_badge_layout.addWidget(badge)
        time_badge = StatusBadge(repair.estimated_time, "info")
        self._risk_badge_layout.addWidget(time_badge)
        self._risk_badge_layout.addStretch()

        self._outcome_label.setText(f"<b>Expected Outcome:</b> {repair.expected_outcome}")
        self._execute_btn.show()
        self._output.hide()

    def _execute_repair(self) -> None:
        if not self._selected_repair_id:
            return
        self._execute_btn.setEnabled(False)
        self._execute_btn.setText("Running...")
        self._output.show()
        self._output.clear()

        self._worker = RepairWorker(self.app.repair_engine, self._selected_repair_id)
        self._worker.finished.connect(self._on_repair_complete)
        self._worker.start()

    def _on_repair_complete(self, result: dict) -> None:
        self._execute_btn.setEnabled(True)
        self._execute_btn.setText("Execute Repair")
        if result.get("success"):
            self._output.setPlainText(result.get("output", "Repair completed successfully."))
        else:
            self._output.setPlainText(f"Error: {result.get('error', 'Unknown error')}")
