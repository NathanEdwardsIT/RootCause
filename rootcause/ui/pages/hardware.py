"""Hardware Analysis page."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QHBoxLayout, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QStackedWidget, QWidget,
)

from rootcause.ui.pages.base_page import BasePage
from rootcause.ui.widgets.cards import Card, InfoRow, MetricCard
from rootcause.ui.widgets.empty_state import EmptyState
from rootcause.ui.theme import Colors


class HardwarePage(BasePage):
    def __init__(self, app_controller, parent=None) -> None:
        super().__init__(app_controller, parent)
        self._build_ui()

    def _build_ui(self) -> None:
        self.add_page_header("Hardware Analysis", "CPU, memory, storage, GPU, and sensor data")

        self._stack = QStackedWidget()

        self._empty = EmptyState("Run a full scan to view hardware details.")
        self._empty.scan_requested.connect(self.request_full_scan)
        self._stack.addWidget(self._empty)

        data_panel = QWidget()
        data_layout = QVBoxLayout(data_panel)
        data_layout.setContentsMargins(0, 0, 0, 0)
        data_layout.setSpacing(16)

        metrics_row = QHBoxLayout()
        self._cpu_card = MetricCard("CPU Cores")
        self._ram_card = MetricCard("Total RAM")
        self._disk_card = MetricCard("Disk Usage")
        self._gpu_card = MetricCard("GPU")
        metrics_row.addWidget(self._cpu_card)
        metrics_row.addWidget(self._ram_card)
        metrics_row.addWidget(self._disk_card)
        metrics_row.addWidget(self._gpu_card)
        data_layout.addLayout(metrics_row)

        self._info_card = Card("Hardware Details")
        self._info_layout = QVBoxLayout()
        self._info_card.add_layout(self._info_layout)
        data_layout.addWidget(self._info_card)

        self._disk_card_table = Card("Storage Devices")
        self._disk_table = QTableWidget()
        self._disk_table.setColumnCount(5)
        self._disk_table.setHorizontalHeaderLabels(["Drive", "Type", "Total", "Used", "Free %"])
        self._disk_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._disk_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._disk_card_table.add_widget(self._disk_table)
        data_layout.addWidget(self._disk_card_table)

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
        snap = self.app.snapshot
        sys_data = snap.get("system", {})
        hw = snap.get("hardware", {})
        wmi = hw.get("wmi_hardware", {})

        cpu = sys_data.get("cpu", {})
        mem = sys_data.get("memory", {})
        self._cpu_card.set_value(str(cpu.get("logical_cores", "?")))
        self._ram_card.set_value(f"{mem.get('total_gb', '?')} GB")
        wmi_ram = wmi.get("total_ram_gb")
        if wmi_ram:
            self._ram_card.set_value(f"{wmi_ram} GB")

        disks = hw.get("disks", [])
        if disks:
            self._disk_card.set_value(f"{disks[0].get('used_percent', 0):.0f}%")

        gpus = wmi.get("gpus", [])
        if gpus:
            self._gpu_card.set_value(gpus[0].get("name", "?")[:20])

        while self._info_layout.count():
            item = self._info_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        rows = [
            ("Manufacturer", wmi.get("manufacturer", "—")),
            ("Model", wmi.get("model", "—")),
            ("CPU", wmi.get("cpu_name", "—")),
            ("CPU Cores", str(wmi.get("cpu_cores", cpu.get("physical_cores", "—")))),
            ("BIOS", wmi.get("bios_version", "—")),
        ]
        for gpu in gpus:
            rows.append((f"GPU", f"{gpu.get('name', '')} (Driver: {gpu.get('driver_version', '?')})"))
        bat = hw.get("battery")
        if bat:
            rows.append(("Battery", f"{bat.get('percent', '?')}% {'(plugged in)' if bat.get('plugged_in') else ''}"))

        temps = hw.get("temperatures", {})
        for sensor, readings in temps.items():
            for r in readings:
                rows.append((f"Temp ({sensor})", f"{r.get('current', '?')}°C"))

        for key, val in rows:
            self._info_layout.addWidget(InfoRow(key, str(val)))

        self._disk_table.setRowCount(len(disks))
        for i, disk in enumerate(disks):
            self._disk_table.setItem(i, 0, QTableWidgetItem(disk.get("mountpoint", "")))
            self._disk_table.setItem(i, 1, QTableWidgetItem(disk.get("fstype", "")))
            self._disk_table.setItem(i, 2, QTableWidgetItem(f"{disk.get('total_gb', 0)} GB"))
            self._disk_table.setItem(i, 3, QTableWidgetItem(f"{disk.get('used_gb', 0)} GB"))
            pct = disk.get("used_percent", 0)
            item = QTableWidgetItem(f"{pct}%")
            if pct > 90:
                item.setForeground(__import__("PyQt6.QtGui", fromlist=["QColor"]).QColor(Colors.ERROR))
            self._disk_table.setItem(i, 4, item)
