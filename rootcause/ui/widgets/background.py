"""Ambient gradient background for content areas."""

from __future__ import annotations

from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QRadialGradient, QColor
from PyQt6.QtCore import Qt, QRectF

from rootcause.ui.theme import Colors


def _rgba(hex_color: str, alpha: int) -> QColor:
    """Create a QColor from hex string with explicit alpha (PyQt6-safe)."""
    color = QColor(hex_color)
    color.setAlpha(alpha)
    return color


class AmbientBackground(QWidget):
    """Paints subtle radial gradient orbs behind page content."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()

        # Base fill
        painter.fillRect(self.rect(), QColor(Colors.BG_PRIMARY))

        # Top-left violet orb
        grad1 = QRadialGradient(w * 0.15, h * 0.1, w * 0.45)
        grad1.setColorAt(0, _rgba("#8b5cf6", 28))
        grad1.setColorAt(0.5, _rgba("#8b5cf6", 10))
        grad1.setColorAt(1, _rgba("#8b5cf6", 0))
        painter.setBrush(grad1)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QRectF(-w * 0.1, -h * 0.15, w * 0.7, h * 0.6))

        # Bottom-right cyan orb
        grad2 = QRadialGradient(w * 0.85, h * 0.9, w * 0.4)
        grad2.setColorAt(0, _rgba("#22d3ee", 20))
        grad2.setColorAt(0.5, _rgba("#22d3ee", 8))
        grad2.setColorAt(1, _rgba("#22d3ee", 0))
        painter.setBrush(grad2)
        painter.drawEllipse(QRectF(w * 0.45, h * 0.55, w * 0.65, h * 0.55))

        # Center subtle accent
        grad3 = QRadialGradient(w * 0.5, h * 0.45, w * 0.35)
        grad3.setColorAt(0, _rgba("#6d28d9", 8))
        grad3.setColorAt(1, _rgba("#6d28d9", 0))
        painter.setBrush(grad3)
        painter.drawEllipse(QRectF(w * 0.2, h * 0.2, w * 0.6, h * 0.5))

        painter.end()
