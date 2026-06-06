"""Network Analysis page."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QHBoxLayout, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QStackedWidget, QWidget, QLabel,
)

from rootcause.ui.pages.base_page import BasePage
from rootcause.ui.widgets.cards import Card, StatusBadge, InfoRow
from rootcause.ui.widgets.empty_state import EmptyState
from rootcause.ui.theme import Colors


class NetworkPage(BasePage):
    def __init__(self, app_controller, parent=None) -> None:
        super().__init__(app_controller, parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.add_page_header("Network Analysis", "Adapters, connectivity, DNS, and routing")

        self._stack = QStackedWidget()
        self._empty = EmptyState("Run a full scan to view network details.")
        self._empty.scan_requested.connect(self.request_full_scan)
        self._stack.addWidget(self._empty)

        data_panel = QWidget()
        data_layout = QVBoxLayout(data_panel)
        data_layout.setContentsMargins(0, 0, 0, 0)
        data_layout.setSpacing(16)

        self._conn_card = Card("Connectivity Status")
        self._conn_layout = QVBoxLayout()
        self._conn_card.add_layout(self._conn_layout)
        data_layout.addWidget(self._conn_card)

        self._iface_card = Card("Network Interfaces")
        self._iface_table = QTableWidget()
        self._iface_table.setColumnCount(3)
        self._iface_table.setHorizontalHeaderLabels(["Interface", "Status", "Addresses"])
        self._iface_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._iface_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._iface_card.add_widget(self._iface_table)
        data_layout.addWidget(self._iface_card)

        self._dns_card = Card("DNS Configuration")
        self._dns_layout = QVBoxLayout()
        self._dns_card.add_layout(self._dns_layout)
        data_layout.addWidget(self._dns_card)

        self._stack.addWidget(data_panel)
        self._layout.addWidget(self._stack)
        self.add_stretch()

    def on_show(self) -> None:
        if self.app.has_snapshot:
            self._stack.setCurrentIndex(1)
            self._populate()
        else:
            self._stack.setCurrentIndex(0)

    def _populate(self) -> None:
        net = self.app.snapshot.get("network", {})

        while self._conn_layout.count():
            item = self._conn_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for target, result in net.get("connectivity", {}).items():
            if isinstance(result, dict):
                reachable = result.get("reachable", False)
                row = QHBoxLayout()
                badge = StatusBadge("ONLINE" if reachable else "OFFLINE",
                                    "success" if reachable else "error")
                row.addWidget(badge)
                label = QLabel(target.replace("_", " ").title())
                label.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; font-size: 12px;")
                row.addWidget(label, 1)
                w = QWidget()
                w.setLayout(row)
                self._conn_layout.addWidget(w)

        interfaces = net.get("interfaces", [])
        self._iface_table.setRowCount(len(interfaces))
        for i, iface in enumerate(interfaces):
            self._iface_table.setItem(i, 0, QTableWidgetItem(iface.get("name", "")))
            status = "Up" if iface.get("is_up") else "Down"
            self._iface_table.setItem(i, 1, QTableWidgetItem(status))
            addrs = ", ".join(
                f"{a['type']}: {a['address']}" for a in iface.get("addresses", [])
            )
            self._iface_table.setItem(i, 2, QTableWidgetItem(addrs))

        while self._dns_layout.count():
            item = self._dns_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        dns = net.get("dns", {})
        servers = dns.get("servers", [])
        if servers:
            for s in servers:
                self._dns_layout.addWidget(InfoRow("DNS Server", s))
        else:
            lbl = QLabel("No DNS servers detected")
            lbl.setStyleSheet(f"color: {Colors.WARNING};")
            self._dns_layout.addWidget(lbl)
