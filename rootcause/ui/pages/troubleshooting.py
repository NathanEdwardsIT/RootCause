"""Troubleshooting Center page."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QGridLayout, QFrame,
)
from PyQt6.QtCore import Qt

from rootcause.config import ISSUE_CATEGORIES, ISSUE_SUBCATEGORIES
from rootcause.core.repair.repair_catalog import get_suite_for_troubleshooting
from rootcause.ui.pages.base_page import BasePage
from rootcause.ui.widgets.cards import Card, StatusBadge
from rootcause.ui.theme import Colors, Radius


class IssueTile(QFrame):
    """Rich troubleshooting issue card with linked repair suite info."""

    def __init__(self, category: str, subcategory: str, parent=None) -> None:
        super().__init__(parent)
        self.category = category
        self.subcategory = subcategory
        self.suite = get_suite_for_troubleshooting(subcategory)

        self.setStyleSheet(f"""
            QFrame {{
                background-color: {Colors.BG_ELEVATED};
                border: none;
                border-radius: {Radius.LG}px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)

        title = QLabel(subcategory)
        title.setStyleSheet(
            f"color: {Colors.TEXT_PRIMARY}; font-size: 14px; font-weight: 600;"
        )
        layout.addWidget(title)

        if self.suite:
            desc_text = self.suite.description
            if len(desc_text) > 200:
                desc_text = desc_text[:200] + "..."
            desc = QLabel(desc_text)
            desc.setWordWrap(True)
            desc.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 11px;")
            layout.addWidget(desc)

            badges = QHBoxLayout()
            badges.setSpacing(6)
            risk_map = {"Low": "success", "Medium": "warning", "High": "error", "Critical": "error"}
            badges.addWidget(StatusBadge(self.suite.risk_level, risk_map.get(self.suite.risk_level, "info")))
            badges.addWidget(StatusBadge(f"{self.suite.step_count} steps", "info"))
            badges.addWidget(StatusBadge(self.suite.estimated_time, "neutral"))
            badges.addStretch()
            layout.addLayout(badges)

            suite_name = QLabel(f"Suite: {self.suite.name}")
            suite_name.setStyleSheet(f"color: {Colors.ACCENT_LIGHT}; font-size: 11px;")
            layout.addWidget(suite_name)

        actions = QHBoxLayout()
        actions.setSpacing(8)

        self.diag_btn = QPushButton("Diagnose First")
        self.diag_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        actions.addWidget(self.diag_btn)

        self.repair_btn = QPushButton("Run Repair Suite")
        self.repair_btn.setObjectName("primary")
        self.repair_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        if not self.suite:
            self.repair_btn.setEnabled(False)
        actions.addWidget(self.repair_btn)
        layout.addLayout(actions)


class TroubleshootingPage(BasePage):
    def __init__(self, app_controller, parent=None) -> None:
        super().__init__(app_controller, parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.add_page_header(
            "Troubleshooting Center",
            "Comprehensive diagnostic and multi-step repair suites for every issue type",
        )

        intro = QLabel(
            "Each issue includes a full evidence-based diagnosis and a linked multi-step repair suite "
            "with restore points, detailed logging, and progress tracking."
        )
        intro.setWordWrap(True)
        intro.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 12px; padding-bottom: 8px;")
        self._layout.addWidget(intro)

        for category in ISSUE_CATEGORIES:
            card = Card(category, variant="elevated")
            subs = ISSUE_SUBCATEGORIES.get(category, [])

            grid = QGridLayout()
            grid.setSpacing(12)
            for i, sub in enumerate(subs):
                tile = IssueTile(category, sub)
                tile.diag_btn.clicked.connect(
                    lambda checked, c=category, s=sub: self._start_diagnose(c, s)
                )
                if tile.suite:
                    tile.repair_btn.clicked.connect(
                        lambda checked, sid=tile.suite.id: self._start_repair(sid)
                    )
                grid.addWidget(tile, i // 2, i % 2)

            card.add_layout(grid)
            self._layout.addWidget(card)

        self.add_stretch()

    def _start_diagnose(self, category: str, subcategory: str) -> None:
        diagnostics_page = self.app.window._pages.get("diagnostics")
        self.app.window.navigate_to("diagnostics")
        if diagnostics_page and hasattr(diagnostics_page, "launch_workflow"):
            diagnostics_page.launch_workflow(category, subcategory)

    def _start_repair(self, suite_id: str) -> None:
        repair_page = self.app.window._pages.get("repair")
        self.app.window.navigate_to("repair")
        if repair_page and hasattr(repair_page, "launch_suite"):
            repair_page.launch_suite(suite_id)
