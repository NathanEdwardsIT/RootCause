"""Empty-state placeholder when scan data is unavailable."""

from __future__ import annotations

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import pyqtSignal

from rootcause.ui.theme import Colors


class EmptyState(QWidget):
    scan_requested = pyqtSignal()

    def __init__(
        self,
        message: str = "No scan data available.",
        parent=None,
    ) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 48, 24, 48)

        icon = QLabel("◎")
        icon.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 32px;")
        icon.setAlignment(__import__("PyQt6.QtCore", fromlist=["Qt"]).Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon)

        text = QLabel(message)
        text.setWordWrap(True)
        text.setAlignment(__import__("PyQt6.QtCore", fromlist=["Qt"]).Qt.AlignmentFlag.AlignCenter)
        text.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 13px;")
        layout.addWidget(text)

        btn = QPushButton("Run Full Scan")
        btn.setObjectName("primary")
        btn.setFixedWidth(180)
        btn.clicked.connect(self.scan_requested.emit)
        layout.addWidget(btn, alignment=__import__("PyQt6.QtCore", fromlist=["Qt"]).Qt.AlignmentFlag.AlignCenter)
