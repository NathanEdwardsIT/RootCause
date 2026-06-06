"""Repair suite progress visualization."""

from __future__ import annotations

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QProgressBar, QHBoxLayout
from PyQt6.QtCore import Qt

from rootcause.ui.theme import Colors


class RepairProgress(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        header = QHBoxLayout()
        self._title = QLabel("Preparing repair...")
        self._title.setStyleSheet(
            f"color: {Colors.TEXT_PRIMARY}; font-size: 13px; font-weight: 600;"
        )
        header.addWidget(self._title, 1)
        self._percent_label = QLabel("0%")
        self._percent_label.setStyleSheet(
            f"color: {Colors.ACCENT}; font-size: 13px; font-weight: 700;"
        )
        header.addWidget(self._percent_label)
        layout.addLayout(header)

        self._bar = QProgressBar()
        self._bar.setRange(0, 100)
        self._bar.setValue(0)
        self._bar.setTextVisible(False)
        self._bar.setFixedHeight(8)
        self._bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: {Colors.BG_TERTIARY};
                border: none;
                border-radius: 4px;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {Colors.ACCENT}, stop:1 {Colors.CYAN});
                border-radius: 4px;
            }}
        """)
        layout.addWidget(self._bar)

        self._step_label = QLabel("")
        self._step_label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 11px;")
        layout.addWidget(self._step_label)

        self._log_preview = QLabel("")
        self._log_preview.setWordWrap(True)
        self._log_preview.setStyleSheet(
            f"color: {Colors.TEXT_MUTED}; font-size: 10px; font-family: Consolas, monospace;"
        )
        self._log_preview.setMaximumHeight(48)
        layout.addWidget(self._log_preview)

    def reset(self) -> None:
        self._bar.setValue(0)
        self._percent_label.setText("0%")
        self._title.setText("Preparing repair...")
        self._step_label.setText("")
        self._log_preview.setText("")

    def update_progress(self, payload: dict) -> None:
        percent = payload.get("percent", 0)
        self._bar.setValue(min(100, max(0, percent)))
        self._percent_label.setText(f"{percent}%")

        if payload.get("step_name"):
            idx = payload.get("step_index", 0)
            total = payload.get("step_total", 0)
            self._title.setText(payload.get("step_name", ""))
            self._step_label.setText(f"Step {idx} of {total}")

        if payload.get("message"):
            self._step_label.setText(payload["message"])

        if payload.get("log_line"):
            self._log_preview.setText(payload["log_line"][-120:])

        phase = payload.get("phase", "")
        if phase == "completed":
            self._bar.setValue(100)
            self._percent_label.setText("100%")
            self._title.setText("Repair suite completed")
        elif phase == "failed":
            self._title.setText("Repair suite failed")
