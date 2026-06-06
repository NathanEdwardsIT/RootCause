"""Settings page."""

from __future__ import annotations

from PyQt6.QtWidgets import QVBoxLayout, QLabel, QCheckBox, QHBoxLayout, QPushButton

from rootcause.config import APP_VERSION, DB_PATH, REPORTS_DIR, DATA_DIR
from rootcause.ui.pages.base_page import BasePage
from rootcause.ui.widgets.cards import Card, InfoRow
from rootcause.ui.theme import Colors


class SettingsPage(BasePage):
    def __init__(self, app_controller, parent=None) -> None:
        super().__init__(app_controller, parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.add_page_header("Settings", "Application preferences and information")

        general = Card("General")
        general_layout = QVBoxLayout()
        self._auto_scan = QCheckBox("Run system scan on startup")
        self._auto_scan.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; font-size: 13px;")
        general_layout.addWidget(self._auto_scan)
        self._notifications = QCheckBox("Show diagnostic notifications")
        self._notifications.setChecked(True)
        self._notifications.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; font-size: 13px;")
        general_layout.addWidget(self._notifications)
        general.add_layout(general_layout)
        self._layout.addWidget(general)

        data_card = Card("Data & Storage")
        data_layout = QVBoxLayout()
        data_layout.addWidget(InfoRow("Database", str(DB_PATH)))
        data_layout.addWidget(InfoRow("Reports", str(REPORTS_DIR)))
        data_layout.addWidget(InfoRow("Data Directory", str(DATA_DIR)))
        data_card.add_layout(data_layout)
        self._layout.addWidget(data_card)

        about = Card("About")
        about_layout = QVBoxLayout()
        about_layout.addWidget(InfoRow("Application", "RootCause"))
        about_layout.addWidget(InfoRow("Version", APP_VERSION))
        about_layout.addWidget(InfoRow("Platform", "Windows"))
        desc = QLabel(
            "RootCause is an advanced personal computer diagnostic and "
            "troubleshooting platform designed for IT technicians and power users."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 12px;")
        about_layout.addWidget(desc)
        about.add_layout(about_layout)
        self._layout.addWidget(about)

        self.add_stretch()
