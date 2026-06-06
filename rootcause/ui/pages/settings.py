"""Settings page."""

from __future__ import annotations

import os
import subprocess

from PyQt6.QtWidgets import QVBoxLayout, QLabel, QCheckBox, QPushButton, QMessageBox
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtCore import QUrl

from rootcause.config import APP_VERSION, DB_PATH, REPORTS_DIR, DATA_DIR, LOGS_DIR
from rootcause.ui.pages.base_page import BasePage
from rootcause.ui.widgets.cards import Card, InfoRow
from rootcause.ui.theme import Colors
from rootcause.utils.admin import is_admin


class SettingsPage(BasePage):
    def __init__(self, app_controller, parent=None) -> None:
        super().__init__(app_controller, parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.add_page_header("Settings", "Application preferences and information")

        general = Card("General")
        general_layout = QVBoxLayout()
        self._auto_scan = QCheckBox("Run system scan on startup")
        self._auto_scan.setChecked(self.app.settings.auto_scan_on_startup)
        self._auto_scan.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; font-size: 13px;")
        self._auto_scan.toggled.connect(self._on_auto_scan_changed)
        general_layout.addWidget(self._auto_scan)

        self._notifications = QCheckBox("Show health alerts after scans")
        self._notifications.setChecked(self.app.settings.notifications_enabled)
        self._notifications.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; font-size: 13px;")
        self._notifications.toggled.connect(self._on_notifications_changed)
        general_layout.addWidget(self._notifications)
        general.add_layout(general_layout)
        self._layout.addWidget(general)

        admin_card = Card("Privileges")
        admin_layout = QVBoxLayout()
        admin_status = "Running as Administrator" if is_admin() else "Standard user (some repairs limited)"
        badge_color = Colors.SUCCESS if is_admin() else Colors.WARNING
        status_lbl = QLabel(admin_status)
        status_lbl.setStyleSheet(f"color: {badge_color}; font-size: 13px; font-weight: 500;")
        admin_layout.addWidget(status_lbl)
        if not is_admin():
            hint = QLabel("Use run_as_admin.bat in the project folder for full repair access.")
            hint.setWordWrap(True)
            hint.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 11px;")
            admin_layout.addWidget(hint)
        admin_card.add_layout(admin_layout)
        self._layout.addWidget(admin_card)

        data_card = Card("Data & Storage")
        data_layout = QVBoxLayout()
        data_layout.addWidget(InfoRow("Database", str(DB_PATH)))
        data_layout.addWidget(InfoRow("Reports", str(REPORTS_DIR)))
        data_layout.addWidget(InfoRow("Exports", str(DATA_DIR / "exports")))
        data_layout.addWidget(InfoRow("Data Directory", str(DATA_DIR)))
        data_card.add_layout(data_layout)
        self._layout.addWidget(data_card)

        logs_card = Card("Logs")
        logs_layout = QVBoxLayout()
        logs_layout.addWidget(InfoRow("Log file", str(LOGS_DIR / "rootcause.log")))
        view_logs_btn = QPushButton("Open Log File")
        view_logs_btn.clicked.connect(self._open_logs)
        logs_layout.addWidget(view_logs_btn)
        logs_card.add_layout(logs_layout)
        self._layout.addWidget(logs_card)

        about = Card("About")
        about_layout = QVBoxLayout()
        about_layout.addWidget(InfoRow("Application", "RootCause"))
        about_layout.addWidget(InfoRow("Version", APP_VERSION))
        about_layout.addWidget(InfoRow("Platform", "Windows"))
        desc = QLabel(
            "Windows desktop tool for system diagnostics, guided troubleshooting, "
            "and software repairs."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 12px;")
        about_layout.addWidget(desc)
        about.add_layout(about_layout)
        self._layout.addWidget(about)

        self.add_stretch()

    def _on_auto_scan_changed(self, checked: bool) -> None:
        self.app.settings.auto_scan_on_startup = checked

    def _on_notifications_changed(self, checked: bool) -> None:
        self.app.settings.notifications_enabled = checked

    def _open_logs(self) -> None:
        log_path = LOGS_DIR / "rootcause.log"
        if not log_path.exists():
            QMessageBox.information(self, "Logs", "No log file yet.")
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(log_path)))
