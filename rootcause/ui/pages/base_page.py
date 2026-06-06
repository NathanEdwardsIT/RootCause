"""Base page layout."""

from __future__ import annotations

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QScrollArea
from PyQt6.QtCore import Qt

from rootcause.ui.widgets.page_header import PageHeader
from rootcause.ui.theme import Spacing


class BasePage(QWidget):
    """Base class for all application pages."""

    def __init__(self, app_controller, parent=None) -> None:
        super().__init__(parent)
        self.app = app_controller
        self._header: PageHeader | None = None

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        outer.addWidget(scroll)

        self._content = QWidget()
        self._layout = QVBoxLayout(self._content)
        self._layout.setContentsMargins(Spacing.PAGE, 32, Spacing.PAGE, 40)
        self._layout.setSpacing(Spacing.SECTION)
        scroll.setWidget(self._content)

    def add_page_header(self, title: str, subtitle: str = "") -> PageHeader:
        self._header = PageHeader(title, subtitle)
        self._layout.addWidget(self._header)
        return self._header

    def add_widget(self, widget: QWidget) -> None:
        self._layout.addWidget(widget)

    def add_stretch(self) -> None:
        self._layout.addStretch()

    def on_show(self) -> None:
        pass

    def request_full_scan(self) -> None:
        """Navigate to dashboard and start a full system scan."""
        self.app.window.navigate_to("dashboard")
        dashboard = self.app.window._pages.get("dashboard")
        if dashboard and hasattr(dashboard, "_run_scan"):
            dashboard._run_scan()
