"""Sleek progress visualization widgets."""

from __future__ import annotations

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar, QFrame
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter, QLinearGradient, QColor

from rootcause.ui.theme import Colors, Radius


class GradientProgressBar(QProgressBar):
    """Progress bar with gradient fill."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setRange(0, 100)
        self.setTextVisible(False)
        self.setFixedHeight(6)
        self.setStyleSheet(f"""
            QProgressBar {{
                background-color: {Colors.BG_ACTIVE};
                border: none;
                border-radius: 3px;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {Colors.ACCENT}, stop:1 {Colors.CYAN});
                border-radius: 3px;
            }}
        """)


class DiagnosticProgress(QWidget):
    """Workflow step indicator with connected line."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        self._steps_layout = QVBoxLayout()
        self._steps_layout.setSpacing(2)
        layout.addLayout(self._steps_layout)

    def set_steps(self, steps: list[str], current: int = 0) -> None:
        while self._steps_layout.count():
            item = self._steps_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for i, step in enumerate(steps):
            row = QHBoxLayout()
            row.setSpacing(12)

            # Step circle
            circle = QLabel()
            circle.setFixedSize(22, 22)
            circle.setAlignment(Qt.AlignmentFlag.AlignCenter)
            if i < current:
                circle.setText("✓")
                circle.setStyleSheet(f"""
                    background-color: {Colors.SUCCESS_MUTED};
                    color: {Colors.SUCCESS};
                    border-radius: 11px;
                    font-size: 10px;
                    font-weight: 700;
                """)
            elif i == current:
                circle.setText(str(i + 1))
                circle.setStyleSheet(f"""
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                        stop:0 {Colors.ACCENT}, stop:1 {Colors.CYAN});
                    color: white;
                    border-radius: 11px;
                    font-size: 10px;
                    font-weight: 700;
                """)
            else:
                circle.setText(str(i + 1))
                circle.setStyleSheet(f"""
                    background-color: {Colors.BG_ELEVATED};
                    color: {Colors.TEXT_MUTED};
                    border: none;
                    border-radius: 11px;
                    font-size: 10px;
                """)
            row.addWidget(circle)

            label = QLabel(step)
            if i == current:
                label.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; font-weight: 600; font-size: 13px;")
            elif i < current:
                label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 12px;")
            else:
                label.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 12px;")
            row.addWidget(label, 1)

            container = QWidget()
            container.setLayout(row)
            self._steps_layout.addWidget(container)


class CollectionProgress(QFrame):
    """Animated collection progress panel."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {Colors.BG_TERTIARY};
                border: none;
                border-radius: {Radius.MD}px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        self._label = QLabel("Ready to scan")
        self._label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 12px; font-weight: 500;")
        layout.addWidget(self._label)

        self._bar = GradientProgressBar()
        layout.addWidget(self._bar)

    def update_progress(self, collector_name: str, current: int, total: int) -> None:
        pct = int((current / total) * 100) if total else 0
        self._bar.setValue(pct)
        self._label.setText(f"Collecting {collector_name.replace('_', ' ')}  ·  {current} of {total}")
        self._label.setStyleSheet(f"color: {Colors.ACCENT_LIGHT}; font-size: 12px; font-weight: 500;")

    def set_complete(self) -> None:
        self._bar.setValue(100)
        self._label.setText("✓  Collection complete")
        self._label.setStyleSheet(f"color: {Colors.SUCCESS}; font-size: 12px; font-weight: 600;")
