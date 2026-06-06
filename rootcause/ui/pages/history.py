"""Scan and diagnostic session history."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QListWidget,
    QListWidgetItem, QTabWidget, QWidget, QMessageBox, QComboBox,
)
from PyQt6.QtCore import Qt

from rootcause.database.repositories import DiagnosticRepository
from rootcause.ui.pages.base_page import BasePage
from rootcause.ui.widgets.cards import Card, InfoRow, StatusBadge
from rootcause.ui.theme import Colors


class HistoryPage(BasePage):
    def __init__(self, app_controller, parent=None) -> None:
        super().__init__(app_controller, parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.add_page_header("History", "Past scans, diagnostics, and comparisons")

        actions = QHBoxLayout()
        export_btn = QPushButton("Export Current Snapshot (JSON)")
        export_btn.setObjectName("primary")
        export_btn.clicked.connect(self._export_snapshot)
        actions.addWidget(export_btn)
        actions.addStretch()
        self._layout.addLayout(actions)

        self._tabs = QTabWidget()

        # Scan history tab
        scan_tab = QWidget()
        scan_layout = QVBoxLayout(scan_tab)
        self._scan_list = QListWidget()
        self._scan_list.currentItemChanged.connect(self._on_scan_selected)
        scan_layout.addWidget(self._scan_list)
        self._tabs.addTab(scan_tab, "Scan History")

        # Compare tab
        compare_tab = QWidget()
        compare_layout = QVBoxLayout(compare_tab)
        compare_card = Card("Compare Two Scans")
        compare_inner = QVBoxLayout()

        row = QHBoxLayout()
        self._older_combo = QComboBox()
        self._newer_combo = QComboBox()
        row.addWidget(QLabel("Older:"))
        row.addWidget(self._older_combo, 1)
        row.addWidget(QLabel("Newer:"))
        row.addWidget(self._newer_combo, 1)
        compare_inner.addLayout(row)

        compare_btn = QPushButton("Compare")
        compare_btn.setObjectName("primary")
        compare_btn.clicked.connect(self._compare_scans)
        compare_inner.addWidget(compare_btn)

        self._compare_result = QVBoxLayout()
        compare_inner.addLayout(self._compare_result)
        compare_card.add_layout(compare_inner)
        compare_layout.addWidget(compare_card)
        self._tabs.addTab(compare_tab, "Compare Scans")

        # Diagnostic sessions tab
        diag_tab = QWidget()
        diag_layout = QVBoxLayout(diag_tab)
        self._session_list = QListWidget()
        self._session_list.currentItemChanged.connect(self._on_session_selected)
        diag_layout.addWidget(self._session_list)

        self._session_detail = Card("Session Details")
        self._session_detail_layout = QVBoxLayout()
        self._session_detail.add_layout(self._session_detail_layout)
        diag_layout.addWidget(self._session_detail)
        self._tabs.addTab(diag_tab, "Diagnostic Sessions")

        self._layout.addWidget(self._tabs)
        self.add_stretch()

    def on_show(self) -> None:
        self._load_scans()
        self._load_sessions()

    def _load_scans(self) -> None:
        self._scan_list.clear()
        self._older_combo.clear()
        self._newer_combo.clear()
        snapshots = self.app.list_snapshots()
        for snap in snapshots:
            ts = snap.created_at.strftime("%Y-%m-%d %H:%M") if snap.created_at else "?"
            label = f"#{snap.id}  Score: {snap.health_score:.0f}/100  ({ts})"
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, snap.id)
            self._scan_list.addItem(item)
            self._older_combo.addItem(label, snap.id)
            self._newer_combo.addItem(label, snap.id)
        if not snapshots:
            self._scan_list.addItem("No scans saved yet. Run a full scan from the Dashboard.")

    def _load_sessions(self) -> None:
        self._session_list.clear()
        repo = DiagnosticRepository(self.app.get_session())
        sessions = repo.get_recent_sessions(25)
        for ds in sessions:
            ts = ds.created_at.strftime("%Y-%m-%d %H:%M") if ds.created_at else "?"
            status = ds.status or "unknown"
            label = f"{ds.category} / {ds.subcategory or '?'}  [{status}]  {ts}"
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, ds.id)
            self._session_list.addItem(item)
        if not sessions:
            self._session_list.addItem("No diagnostic sessions yet.")

    def _on_scan_selected(self, current: QListWidgetItem | None, _previous) -> None:
        if not current or current.data(Qt.ItemDataRole.UserRole) is None:
            return

    def _on_session_selected(self, current: QListWidgetItem | None, _previous) -> None:
        while self._session_detail_layout.count():
            item = self._session_detail_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not current:
            return
        session_id = current.data(Qt.ItemDataRole.UserRole)
        if session_id is None:
            return

        from rootcause.database.models import DiagnosticSession
        ds = (
            self.app.get_session()
            .query(DiagnosticSession)
            .filter(DiagnosticSession.id == session_id)
            .first()
        )
        if not ds:
            return

        self._session_detail_layout.addWidget(InfoRow("Category", ds.category))
        if ds.subcategory:
            self._session_detail_layout.addWidget(InfoRow("Subcategory", ds.subcategory))
        self._session_detail_layout.addWidget(InfoRow("Status", ds.status or "unknown"))
        if ds.confidence_score:
            self._session_detail_layout.addWidget(
                InfoRow("Confidence", f"{ds.confidence_score:.0%}")
            )
        if ds.root_cause:
            cause = QLabel(f"<b>Root cause:</b> {ds.root_cause}")
            cause.setWordWrap(True)
            cause.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; font-size: 12px;")
            self._session_detail_layout.addWidget(cause)
        for res in (ds.resolutions or []):
            lbl = QLabel(f"  • {res}")
            lbl.setWordWrap(True)
            lbl.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 12px;")
            self._session_detail_layout.addWidget(lbl)

    def _compare_scans(self) -> None:
        while self._compare_result.count():
            item = self._compare_result.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        older_id = self._older_combo.currentData()
        newer_id = self._newer_combo.currentData()
        if older_id is None or newer_id is None:
            QMessageBox.information(self, "Compare", "Select two scans to compare.")
            return
        if older_id == newer_id:
            QMessageBox.information(self, "Compare", "Select two different scans.")
            return

        try:
            result = self.app.compare_snapshots(older_id, newer_id)
        except ValueError as exc:
            QMessageBox.warning(self, "Compare", str(exc))
            return

        delta = result["score_delta"]
        sign = "+" if delta >= 0 else ""
        self._compare_result.addWidget(StatusBadge(
            f"Score change: {sign}{delta}", "success" if delta >= 0 else "error"
        ))

        if result["resolved"]:
            self._compare_result.addWidget(QLabel("<b>Resolved issues:</b>"))
            for issue in result["resolved"]:
                lbl = QLabel(f"  ✓ {issue}")
                lbl.setStyleSheet(f"color: {Colors.SUCCESS}; font-size: 12px;")
                self._compare_result.addWidget(lbl)

        if result["new_issues"]:
            self._compare_result.addWidget(QLabel("<b>New issues:</b>"))
            for issue in result["new_issues"]:
                lbl = QLabel(f"  • {issue}")
                lbl.setStyleSheet(f"color: {Colors.WARNING}; font-size: 12px;")
                self._compare_result.addWidget(lbl)

        if not result["resolved"] and not result["new_issues"]:
            self._compare_result.addWidget(QLabel("No issue changes between these scans."))

    def _export_snapshot(self) -> None:
        if not self.app.has_snapshot:
            QMessageBox.information(
                self, "Export", "No snapshot available. Run a full scan first."
            )
            return
        try:
            path = self.app.export_snapshot_json()
            QMessageBox.information(self, "Export", f"Snapshot exported to:\n{path}")
        except ValueError as exc:
            QMessageBox.warning(self, "Export", str(exc))
