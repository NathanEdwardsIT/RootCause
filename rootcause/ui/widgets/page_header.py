"""Premium page header with accent gradient line."""

from __future__ import annotations

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PyQt6.QtGui import QPainter, QLinearGradient, QColor
from PyQt6.QtCore import Qt, QRect

from rootcause.ui.theme import Colors


class AccentLine(QFrame):
    """Thin gradient accent divider."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedHeight(2)
        self.setMinimumWidth(80)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        grad = QLinearGradient(0, 0, self.width(), 0)
        grad.setColorAt(0, QColor(Colors.ACCENT))
        grad.setColorAt(0.5, QColor(Colors.CYAN))
        grad.setColorAt(1, QColor(Colors.ACCENT_DARK))
        painter.fillRect(QRect(0, 0, self.width(), self.height()), grad)
        painter.end()


class PageHeader(QWidget):
    """Styled page title block with optional right-side actions."""

    def __init__(self, title: str, subtitle: str = "", parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 8)
        layout.setSpacing(6)

        top = QHBoxLayout()
        text_col = QVBoxLayout()
        text_col.setSpacing(4)

        self._title = QLabel(title)
        self._title.setObjectName("pageTitle")
        text_col.addWidget(self._title)

        if subtitle:
            self._subtitle = QLabel(subtitle)
            self._subtitle.setObjectName("pageSubtitle")
            self._subtitle.setWordWrap(True)
            text_col.addWidget(self._subtitle)

        top.addLayout(text_col, 1)
        self._actions = QHBoxLayout()
        self._actions.setSpacing(10)
        top.addLayout(self._actions)
        layout.addLayout(top)

    def add_action(self, widget: QWidget) -> None:
        self._actions.addWidget(widget)
