"""Main application window with ambient background."""

from __future__ import annotations

from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QStackedWidget, QVBoxLayout
from PyQt6.QtCore import Qt, QTimer

from rootcause.ui.widgets.sidebar import Sidebar
from rootcause.ui.widgets.background import AmbientBackground
from rootcause.ui.widgets.transitions import fade_in
from rootcause.ui.pages.dashboard import DashboardPage
from rootcause.ui.pages.diagnostics import DiagnosticsPage
from rootcause.ui.pages.troubleshooting import TroubleshootingPage
from rootcause.ui.pages.system_health import SystemHealthPage
from rootcause.ui.pages.hardware import HardwarePage
from rootcause.ui.pages.network import NetworkPage
from rootcause.ui.pages.events import EventsPage
from rootcause.ui.pages.repair import RepairPage
from rootcause.ui.pages.reports import ReportsPage
from rootcause.ui.pages.knowledge import KnowledgePage
from rootcause.ui.pages.settings import SettingsPage
from rootcause.ui.pages.history import HistoryPage


class MainWindow(QMainWindow):
    def __init__(self, app_controller) -> None:
        super().__init__()
        self.app = app_controller
        self.setWindowTitle("RootCause")
        self.setMinimumSize(1280, 820)
        self.resize(1440, 920)

        # Root with ambient background
        root = AmbientBackground()
        self.setCentralWidget(root)
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self._sidebar = Sidebar()
        self._sidebar.page_changed.connect(self._on_page_changed)
        self._sidebar.search_triggered.connect(self._on_search)
        root_layout.addWidget(self._sidebar)

        # Content area
        content_shell = QWidget()
        content_layout = QVBoxLayout(content_shell)
        content_layout.setContentsMargins(0, 0, 0, 0)

        self._stack = QStackedWidget()
        content_layout.addWidget(self._stack)
        root_layout.addWidget(content_shell, 1)

        self._pages: dict[str, QWidget] = {}
        page_classes = {
            "dashboard": DashboardPage,
            "diagnostics": DiagnosticsPage,
            "troubleshooting": TroubleshootingPage,
            "health": SystemHealthPage,
            "hardware": HardwarePage,
            "network": NetworkPage,
            "events": EventsPage,
            "repair": RepairPage,
            "reports": ReportsPage,
            "history": HistoryPage,
            "knowledge": KnowledgePage,
            "settings": SettingsPage,
        }

        for page_id, page_class in page_classes.items():
            page = page_class(app_controller)
            self._pages[page_id] = page
            self._stack.addWidget(page)

        self._page_index = {pid: i for i, pid in enumerate(page_classes.keys())}
        self._stack.setCurrentIndex(0)

    def schedule_startup_scan(self) -> None:
        """Run a full scan shortly after the window is shown."""
        QTimer.singleShot(500, self._trigger_startup_scan)

    def _trigger_startup_scan(self) -> None:
        dashboard = self._pages.get("dashboard")
        if dashboard and hasattr(dashboard, "_run_scan"):
            dashboard._run_scan()

    def _on_page_changed(self, page_id: str) -> None:
        if page_id in self._page_index:
            self._stack.setCurrentIndex(self._page_index[page_id])
            page = self._pages.get(page_id)
            if page:
                fade_in(page)
                if hasattr(page, "on_show"):
                    page.on_show()

    def _on_search(self, query: str) -> None:
        self.navigate_to("knowledge")
        knowledge_page = self._pages.get("knowledge")
        if knowledge_page and hasattr(knowledge_page, "search"):
            knowledge_page.search(query)

    def navigate_to(self, page_id: str) -> None:
        self._sidebar.set_active(page_id)
        self._on_page_changed(page_id)
