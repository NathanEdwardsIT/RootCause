"""Premium animated health score gauge."""

from __future__ import annotations

import math

from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtProperty, QRectF
from PyQt6.QtGui import (
    QPainter, QPen, QColor, QFont, QConicalGradient,
    QRadialGradient, QLinearGradient,
)

from rootcause.ui.theme import Colors


class HealthGauge(QWidget):
    """Animated circular gauge with gradient arc and glow."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setMinimumSize(200, 200)
        self._score = 0.0
        self._display_score = 0.0
        self._grade = ""
        self._animation = QPropertyAnimation(self, b"displayScore")
        self._animation.setDuration(1400)
        self._animation.setEasingCurve(QEasingCurve.Type.OutCubic)

    def get_display_score(self) -> float:
        return self._display_score

    def set_display_score(self, value: float) -> None:
        self._display_score = value
        self.update()

    displayScore = pyqtProperty(float, get_display_score, set_display_score)

    def set_score(self, score: float, grade: str = "") -> None:
        self._score = score
        self._grade = grade
        self._animation.stop()
        self._animation.setStartValue(self._display_score)
        self._animation.setEndValue(score)
        self._animation.start()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        cx, cy = w / 2, h / 2
        size = min(w, h) - 24
        x = (w - size) / 2
        y = (h - size) / 2
        rect = QRectF(x, y, size, size)

        score_color = QColor(self._score_color(self._display_score))

        # Outer glow
        glow = QRadialGradient(cx, cy, size * 0.55)
        glow.setColorAt(0.6, QColor(score_color.red(), score_color.green(), score_color.blue(), 0))
        glow.setColorAt(0.85, QColor(score_color.red(), score_color.green(), score_color.blue(), 25))
        glow.setColorAt(1, QColor(score_color.red(), score_color.green(), score_color.blue(), 0))
        painter.setBrush(glow)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(rect.adjusted(-8, -8, 8, 8))

        # Track ring
        pen = QPen(QColor(Colors.BG_ACTIVE), 12)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawArc(rect.toRect(), 225 * 16, -270 * 16)

        # Inner track
        inner = rect.adjusted(18, 18, -18, -18)
        pen = QPen(QColor(Colors.BG_ELEVATED), 2)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(inner)

        # Score arc with gradient simulation via conical
        if self._display_score > 0:
            span = int(-270 * (self._display_score / 100) * 16)
            pen = QPen(score_color, 12)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(pen)
            painter.drawArc(rect.toRect(), 225 * 16, span)

            # Bright tip on arc
            angle_rad = math.radians(225 - 270 * (self._display_score / 100))
            tip_x = cx + (size / 2 - 6) * math.cos(angle_rad)
            tip_y = cy - (size / 2 - 6) * math.sin(angle_rad)
            painter.setBrush(QColor("#ffffff"))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(QRectF(tip_x - 4, tip_y - 4, 8, 8))

        # Score number
        painter.setPen(QColor(Colors.TEXT_PRIMARY))
        font = QFont("Segoe UI", 36, QFont.Weight.Bold)
        font.setLetterSpacing(QFont.SpacingType.PercentageSpacing, 95)
        painter.setFont(font)
        painter.drawText(rect.toRect().adjusted(0, -12, 0, 0),
                         Qt.AlignmentFlag.AlignCenter, f"{self._display_score:.0f}")

        # Grade pill
        if self._grade:
            grade_rect = QRectF(cx - 40, cy + size * 0.22, 80, 22)
            painter.setBrush(QColor(score_color.red(), score_color.green(), score_color.blue(), 40))
            painter.setPen(QPen(QColor(score_color.red(), score_color.green(), score_color.blue(), 80), 1))
            painter.drawRoundedRect(grade_rect, 11, 11)
            font = QFont("Segoe UI", 10, QFont.Weight.DemiBold)
            painter.setFont(font)
            painter.setPen(score_color)
            painter.drawText(grade_rect, Qt.AlignmentFlag.AlignCenter, self._grade.upper())

        painter.end()

    def _score_color(self, score: float) -> str:
        if score >= 90:
            return Colors.SCORE_EXCELLENT
        elif score >= 75:
            return Colors.SCORE_GOOD
        elif score >= 60:
            return Colors.SCORE_FAIR
        elif score >= 40:
            return Colors.SCORE_POOR
        return Colors.SCORE_CRITICAL
