"""Troubleshooting Center page."""

from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout

from rootcause.config import ISSUE_CATEGORIES, ISSUE_SUBCATEGORIES
from rootcause.ui.pages.base_page import BasePage
from rootcause.ui.widgets.cards import Card, SubcategoryChip


class TroubleshootingPage(BasePage):
    def __init__(self, app_controller, parent=None) -> None:
        super().__init__(app_controller, parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.add_page_header(
            "Troubleshooting Center",
            "Select any issue to launch an automated diagnostic and repair workflow",
        )

        for category in ISSUE_CATEGORIES:
            card = Card(category, variant="elevated")
            subs = ISSUE_SUBCATEGORIES.get(category, [])
            grid = QHBoxLayout()
            grid.setSpacing(10)
            for sub in subs:
                btn = SubcategoryChip(sub)
                btn.clicked.connect(lambda checked, c=category, s=sub: self._start_troubleshoot(c, s))
                grid.addWidget(btn)
            grid.addStretch()
            card.add_layout(grid)
            self._layout.addWidget(card)

        self.add_stretch()

    def _start_troubleshoot(self, category: str, subcategory: str) -> None:
        diagnostics_page = self.app.window._pages.get("diagnostics")
        self.app.window.navigate_to("diagnostics")
        if diagnostics_page and hasattr(diagnostics_page, "launch_workflow"):
            diagnostics_page.launch_workflow(category, subcategory)
