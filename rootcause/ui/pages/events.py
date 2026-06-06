"""Event Log Analysis page."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QHBoxLayout, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QTabWidget, QWidget, QStackedWidget,
)

from rootcause.core.analysis.event_analyzer import EventLogAnalyzer
from rootcause.ui.pages.base_page import BasePage
from rootcause.ui.widgets.cards import Card, MetricCard
from rootcause.ui.widgets.empty_state import EmptyState
from rootcause.ui.theme import Colors


class EventsPage(BasePage):
    def __init__(self, app_controller, parent=None) -> None:
        super().__init__(app_controller, parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.add_page_header("Event Log Analysis", "System and application event log review")

        self._stack = QStackedWidget()
        self._empty = EmptyState("Run a full scan to analyze event logs.")
        self._empty.scan_requested.connect(self.request_full_scan)
        self._stack.addWidget(self._empty)

        data_panel = QWidget()
        data_layout = QVBoxLayout(data_panel)
        data_layout.setContentsMargins(0, 0, 0, 0)
        data_layout.setSpacing(16)

        metrics = QHBoxLayout()
        self._sys_errors = MetricCard("System Errors")
        self._app_errors = MetricCard("App Errors")
        self._warnings = MetricCard("Warnings")
        self._repeated = MetricCard("Repeated Failures")
        metrics.addWidget(self._sys_errors)
        metrics.addWidget(self._app_errors)
        metrics.addWidget(self._warnings)
        metrics.addWidget(self._repeated)
        data_layout.addLayout(metrics)

        self._tabs = QTabWidget()
        self._critical_table = self._make_table(["Time", "Level", "Provider", "Message"])
        self._warnings_table = self._make_table(["Time", "Level", "Provider", "Message"])
        self._repeated_table = self._make_table(["Provider", "Event ID", "Count", "Severity"])

        self._tabs.addTab(self._wrap(self._critical_table), "Critical & Errors")
        self._tabs.addTab(self._wrap(self._warnings_table), "Warnings")
        self._tabs.addTab(self._wrap(self._repeated_table), "Repeated Failures")
        data_layout.addWidget(self._tabs)

        self._rec_card = Card("Recommendations")
        self._rec_layout = QVBoxLayout()
        self._rec_card.add_layout(self._rec_layout)
        data_layout.addWidget(self._rec_card)

        self._stack.addWidget(data_panel)
        self._layout.addWidget(self._stack)
        self.add_stretch()

    def _make_table(self, headers: list[str]) -> QTableWidget:
        table = QTableWidget()
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setAlternatingRowColors(True)
        return table

    def _wrap(self, widget: QWidget) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.addWidget(widget)
        return w

    def on_show(self) -> None:
        if self.app.has_snapshot:
            self._stack.setCurrentIndex(1)
            self._populate()
        else:
            self._stack.setCurrentIndex(0)

    def _populate(self) -> None:
        events_data = self.app.snapshot.get("events", {})
        analysis = EventLogAnalyzer().analyze(events_data)
        summary = analysis.get("summary", {})

        self._sys_errors.set_value(str(summary.get("system_errors", 0)),
                                   Colors.ERROR if summary.get("system_errors", 0) > 5 else "")
        self._app_errors.set_value(str(summary.get("application_errors", 0)),
                                    Colors.ERROR if summary.get("application_errors", 0) > 5 else "")
        self._warnings.set_value(str(summary.get("system_warnings", 0) + summary.get("application_warnings", 0)))
        self._repeated.set_value(str(len(analysis.get("repeated_failures", []))))

        self._fill_events_table(self._critical_table, analysis.get("critical_events", []))
        self._fill_events_table(self._warnings_table, analysis.get("warnings", []))

        repeated = analysis.get("repeated_failures", [])
        self._repeated_table.setRowCount(len(repeated))
        for i, r in enumerate(repeated):
            self._repeated_table.setItem(i, 0, QTableWidgetItem(r.get("provider", "")))
            self._repeated_table.setItem(i, 1, QTableWidgetItem(str(r.get("event_id", ""))))
            self._repeated_table.setItem(i, 2, QTableWidgetItem(str(r.get("count", ""))))
            self._repeated_table.setItem(i, 3, QTableWidgetItem(r.get("severity", "")))

        while self._rec_layout.count():
            item = self._rec_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for rec in analysis.get("recommendations", []):
            lbl = QLabel(f"• {rec}")
            lbl.setWordWrap(True)
            lbl.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; font-size: 12px; padding: 2px 0;")
            self._rec_layout.addWidget(lbl)

    def _fill_events_table(self, table: QTableWidget, events: list[dict]) -> None:
        table.setRowCount(len(events))
        for i, ev in enumerate(events):
            time_str = str(ev.get("time", ""))[:19]
            table.setItem(i, 0, QTableWidgetItem(time_str))
            table.setItem(i, 1, QTableWidgetItem(ev.get("level", "")))
            table.setItem(i, 2, QTableWidgetItem(ev.get("provider", "")))
            table.setItem(i, 3, QTableWidgetItem(ev.get("message", "")[:120]))
