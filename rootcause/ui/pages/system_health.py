"""System Health page with detailed scoring breakdown."""

from __future__ import annotations

from PyQt6.QtWidgets import QHBoxLayout, QVBoxLayout, QLabel, QProgressBar, QPushButton

from rootcause.ui.pages.base_page import BasePage
from rootcause.ui.widgets.cards import Card, StatusBadge
from rootcause.ui.widgets.health_gauge import HealthGauge
from rootcause.ui.theme import Colors


class SystemHealthPage(BasePage):
    def __init__(self, app_controller, parent=None) -> None:
        super().__init__(app_controller, parent)
        self._build_ui()

    def _build_ui(self) -> None:
        header = self.add_page_header(
            "System Health",
            "Weighted analysis across performance, security, storage, and stability",
        )
        refresh_btn = QPushButton("Refresh Score")
        refresh_btn.setObjectName("primary")
        refresh_btn.setFixedHeight(40)
        refresh_btn.clicked.connect(self._refresh)
        header.add_action(refresh_btn)

        top = QHBoxLayout()
        top.setSpacing(16)
        gauge_card = Card("Overall Health", variant="elevated")
        self._gauge = HealthGauge()
        gauge_card.add_widget(self._gauge)
        top.addWidget(gauge_card, 1)

        self._breakdown_card = Card("Score Breakdown", variant="elevated")
        self._breakdown_layout = QVBoxLayout()
        self._breakdown_card.add_layout(self._breakdown_layout)
        top.addWidget(self._breakdown_card, 2)

        self._layout.addLayout(top)

        self._issues_card = Card("Areas Needing Attention", variant="elevated")
        self._issues_layout = QVBoxLayout()
        self._issues_card.add_layout(self._issues_layout)
        self._layout.addWidget(self._issues_card)

        self.add_stretch()

    def on_show(self) -> None:
        self._refresh()

    def _refresh(self) -> None:
        if not self.app._cached_snapshot:
            self.app.run_full_collection()
        health = self.app.health
        self._gauge.set_score(health.get("overall", 0), health.get("grade", ""))

        while self._breakdown_layout.count():
            item = self._breakdown_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for category, score in health.get("breakdown", {}).items():
            row = QHBoxLayout()
            label = QLabel(category.replace("_", " ").title())
            label.setFixedWidth(120)
            label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 12px;")
            row.addWidget(label)

            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(int(score))
            bar.setFixedHeight(8)
            bar.setTextVisible(False)
            color = Colors.SUCCESS if score >= 70 else Colors.WARNING if score >= 50 else Colors.ERROR
            bar.setStyleSheet(f"QProgressBar::chunk {{ background-color: {color}; border-radius: 4px; }}")
            row.addWidget(bar, 1)

            score_label = QLabel(f"{score:.0f}")
            score_label.setFixedWidth(30)
            score_label.setStyleSheet(f"color: {color}; font-weight: 600; font-size: 12px;")
            row.addWidget(score_label)

            from PyQt6.QtWidgets import QWidget
            w = QWidget()
            w.setLayout(row)
            self._breakdown_layout.addWidget(w)

        while self._issues_layout.count():
            item = self._issues_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        issues = health.get("issues", [])
        if not issues:
            lbl = QLabel("No health issues detected.")
            lbl.setStyleSheet(f"color: {Colors.SUCCESS}; font-size: 13px;")
            self._issues_layout.addWidget(lbl)
        else:
            for issue in issues:
                row = QHBoxLayout()
                badge = StatusBadge(issue.get("severity", "info").upper(), issue.get("severity", "info"))
                row.addWidget(badge)
                msg = QLabel(issue.get("message", ""))
                msg.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; font-size: 12px;")
                row.addWidget(msg, 1)
                from PyQt6.QtWidgets import QWidget
                w = QWidget()
                w.setLayout(row)
                self._issues_layout.addWidget(w)
