"""Reports page."""

from __future__ import annotations

import os
from PyQt6.QtWidgets import QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QListWidget, QListWidgetItem
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtCore import QUrl

from rootcause.database.session import get_session
from rootcause.database.repositories import ReportRepository
from rootcause.ui.pages.base_page import BasePage
from rootcause.ui.widgets.cards import Card
from rootcause.ui.theme import Colors


class ReportWorker(QThread):
    finished = pyqtSignal(str)

    def __init__(self, app_controller) -> None:
        super().__init__()
        self.app = app_controller

    def run(self) -> None:
        if not self.app._cached_snapshot:
            self.app.run_full_collection()
        findings = self.app.diagnostic_engine.run_quick_scan(self.app.snapshot)
        path = self.app.report_generator.generate(
            self.app.snapshot, self.app.health, findings=findings
        )
        self.finished.emit(path)


class ReportsPage(BasePage):
    def __init__(self, app_controller, parent=None) -> None:
        super().__init__(app_controller, parent)
        self._worker: ReportWorker | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        self.add_page_header("Reports", "Generate and manage diagnostic PDF reports")

        action = QHBoxLayout()
        self._gen_btn = QPushButton("Generate New Report")
        self._gen_btn.setObjectName("primary")
        self._gen_btn.clicked.connect(self._generate_report)
        action.addWidget(self._gen_btn)
        action.addStretch()
        self._layout.addLayout(action)

        self._status = QLabel("")
        self._status.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 12px;")
        self._layout.addWidget(self._status)

        card = Card("Report History")
        self._report_list = QListWidget()
        self._report_list.itemDoubleClicked.connect(self._open_report)
        card.add_widget(self._report_list)
        self._layout.addWidget(card)

        self.add_stretch()

    def on_show(self) -> None:
        self._load_reports()

    def _load_reports(self) -> None:
        self._report_list.clear()
        session = get_session()
        reports = ReportRepository(session).get_all()
        for report in reports:
            item = QListWidgetItem(
                f"{report.title} — Score: {report.health_score:.0f} — "
                f"{report.created_at.strftime('%Y-%m-%d %H:%M') if report.created_at else ''}"
            )
            item.setData(256, report.file_path)
            self._report_list.addItem(item)
        if not reports:
            self._report_list.addItem("No reports generated yet.")

    def _generate_report(self) -> None:
        self._gen_btn.setEnabled(False)
        self._gen_btn.setText("Generating...")
        self._status.setText("Collecting data and generating PDF report...")

        self._worker = ReportWorker(self.app)
        self._worker.finished.connect(self._on_report_generated)
        self._worker.start()

    def _on_report_generated(self, path: str) -> None:
        self._gen_btn.setEnabled(True)
        self._gen_btn.setText("Generate New Report")
        self._status.setText(f"Report saved: {path}")
        self._status.setStyleSheet(f"color: {Colors.SUCCESS}; font-size: 12px;")
        self._load_reports()

    def _open_report(self, item: QListWidgetItem) -> None:
        path = item.data(256)
        if path and os.path.exists(path):
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))
