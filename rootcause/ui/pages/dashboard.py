"""Dashboard - system overview."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QGridLayout,
)
from PyQt6.QtCore import QThread, pyqtSignal, Qt

from rootcause.ui.pages.base_page import BasePage
from rootcause.ui.widgets.cards import Card, MetricCard, StatusBadge, InfoRow, HeroCard
from rootcause.ui.widgets.health_gauge import HealthGauge
from rootcause.ui.widgets.progress import CollectionProgress
from rootcause.ui.theme import Colors


class CollectionWorker(QThread):
    finished = pyqtSignal(dict)
    progress = pyqtSignal(str, int, int)

    def __init__(self, app_controller) -> None:
        super().__init__()
        self.app = app_controller

    def run(self) -> None:
        self.app.collector.set_progress_callback(
            lambda name, cur, total: self.progress.emit(name, cur, total)
        )
        snapshot = self.app.run_full_collection()
        self.finished.emit(snapshot)


class DashboardPage(BasePage):
    def __init__(self, app_controller, parent=None) -> None:
        super().__init__(app_controller, parent)
        self._worker: CollectionWorker | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        header = self.add_page_header(
            "Dashboard",
            "Real-time system intelligence and diagnostic overview",
        )

        self._scan_btn = QPushButton("  Run Full System Scan")
        self._scan_btn.setObjectName("primary")
        self._scan_btn.setFixedHeight(42)
        self._scan_btn.setMinimumWidth(200)
        self._scan_btn.clicked.connect(self._run_scan)
        header.add_action(self._scan_btn)

        self._progress = CollectionProgress()
        self._progress.hide()
        self._layout.addWidget(self._progress)

        # Hero row
        hero = HeroCard()
        hero_layout = QHBoxLayout()
        hero_layout.setSpacing(32)

        gauge_col = QVBoxLayout()
        gauge_col.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._gauge = HealthGauge()
        self._gauge.setMinimumSize(200, 200)
        gauge_col.addWidget(self._gauge)
        hero_layout.addLayout(gauge_col)

        hero_text = QVBoxLayout()
        hero_text.setSpacing(8)
        hero_title = QLabel("System Health Score")
        hero_title.setStyleSheet(f"""
            color: {Colors.TEXT_PRIMARY};
            font-size: 22px;
            font-weight: 700;
            letter-spacing: -0.3px;
        """)
        hero_text.addWidget(hero_title)
        self._hero_desc = QLabel(
            "Run a full scan to analyze performance, security, storage, "
            "stability, and more across your entire system."
        )
        self._hero_desc.setWordWrap(True)
        self._hero_desc.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 13px; line-height: 1.5;")
        hero_text.addWidget(self._hero_desc)
        hero_text.addStretch()
        hero_layout.addLayout(hero_text, 1)

        # Metrics in hero
        metrics_grid = QGridLayout()
        metrics_grid.setSpacing(12)
        self._metric_cpu = MetricCard("CPU Usage", icon="⚡")
        self._metric_ram = MetricCard("Memory", icon="◫")
        self._metric_disk = MetricCard("Disk Space", icon="▤")
        self._metric_net = MetricCard("Network", icon="⬡")
        metrics_grid.addWidget(self._metric_cpu, 0, 0)
        metrics_grid.addWidget(self._metric_ram, 0, 1)
        metrics_grid.addWidget(self._metric_disk, 1, 0)
        metrics_grid.addWidget(self._metric_net, 1, 1)
        hero_layout.addLayout(metrics_grid, 2)

        hero.add_layout(hero_layout)
        self._layout.addWidget(hero)

        # Bottom cards
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(16)

        self._sys_card = Card("System Information", variant="elevated")
        self._sys_info_layout = QVBoxLayout()
        self._sys_card.add_layout(self._sys_info_layout)
        bottom_row.addWidget(self._sys_card, 1)

        self._findings_card = Card("Recent Findings", variant="elevated")
        self._findings_layout = QVBoxLayout()
        self._findings_card.add_layout(self._findings_layout)
        bottom_row.addWidget(self._findings_card, 1)

        self._layout.addLayout(bottom_row)
        self.add_stretch()

    def on_show(self) -> None:
        if self.app._cached_snapshot:
            self._update_display()

    def _run_scan(self) -> None:
        self._scan_btn.setEnabled(False)
        self._scan_btn.setText("  Scanning...")
        self._progress.show()
        self._progress._bar.setValue(0)

        self._worker = CollectionWorker(self.app)
        self._worker.progress.connect(self._on_progress)
        self._worker.finished.connect(self._on_scan_complete)
        self._worker.start()

    def _on_progress(self, name: str, current: int, total: int) -> None:
        self._progress.update_progress(name, current, total)

    def _on_scan_complete(self, snapshot: dict) -> None:
        self._progress.set_complete()
        self._scan_btn.setEnabled(True)
        self._scan_btn.setText("  Run Full System Scan")
        self._update_display()
        self.app.notify_if_needed()

    def _update_display(self) -> None:
        health = self.app.health
        snapshot = self.app.snapshot

        self._gauge.set_score(health.get("overall", 0), health.get("grade", ""))
        self._hero_desc.setText(
            f"Your system scored {health.get('overall', 0):.0f}/100 — "
            f"{health.get('grade', 'Unknown')}. "
            f"{len(health.get('issues', []))} area(s) may need attention."
        )

        sys_data = snapshot.get("system", {})
        cpu = sys_data.get("cpu", {})
        mem = sys_data.get("memory", {})
        self._metric_cpu.set_value(
            f"{cpu.get('usage_percent', 0):.0f}%",
            Colors.WARNING if cpu.get("usage_percent", 0) > 70 else Colors.SUCCESS,
        )
        self._metric_ram.set_value(
            f"{mem.get('used_percent', 0):.0f}%",
            Colors.WARNING if mem.get("used_percent", 0) > 80 else Colors.SUCCESS,
        )

        disks = snapshot.get("hardware", {}).get("disks", [])
        if disks:
            main_disk = disks[0]
            self._metric_disk.set_value(
                f"{main_disk.get('used_percent', 0):.0f}%",
                Colors.WARNING if main_disk.get("used_percent", 0) > 85 else Colors.SUCCESS,
            )

        net = snapshot.get("network", {})
        conn = net.get("connectivity", {})
        reachable = sum(1 for v in conn.values() if isinstance(v, dict) and v.get("reachable"))
        total = len(conn) or 1
        self._metric_net.set_value(
            f"{reachable}/{total}",
            Colors.SUCCESS if reachable == total else Colors.WARNING,
        )

        while self._sys_info_layout.count():
            item = self._sys_info_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        hw = snapshot.get("hardware", {}).get("wmi_hardware", {})
        os_info = sys_data.get("os", {})
        rows = [
            ("Hostname", os_info.get("hostname", "—")),
            ("Operating System", f"Windows {os_info.get('release', '—')}"),
            ("Processor", hw.get("cpu_name", f"{cpu.get('logical_cores', '?')} cores")),
            ("Memory", f"{mem.get('total_gb', '?')} GB"),
            ("Machine", f"{hw.get('manufacturer', '')} {hw.get('model', '')}".strip() or "—"),
        ]
        for key, val in rows:
            self._sys_info_layout.addWidget(InfoRow(key, str(val)))

        while self._findings_layout.count():
            item = self._findings_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        findings = self.app.diagnostic_engine.run_quick_scan(snapshot)
        if not findings:
            empty = QLabel("✓  No issues detected — your system looks healthy.")
            empty.setStyleSheet(f"color: {Colors.SUCCESS}; font-size: 13px; font-weight: 500; padding: 8px 0;")
            self._findings_layout.addWidget(empty)
        else:
            for finding in findings[:8]:
                row = QHBoxLayout()
                row.setSpacing(10)
                sev = finding.get("severity", "info")
                badge = StatusBadge(sev.upper(), sev)
                row.addWidget(badge)
                title = QLabel(finding.get("title", ""))
                title.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; font-size: 13px;")
                title.setWordWrap(True)
                row.addWidget(title, 1)
                container = QWidget()
                container.setLayout(row)
                self._findings_layout.addWidget(container)
