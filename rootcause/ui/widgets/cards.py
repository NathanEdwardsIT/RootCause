"""Premium card and metric widgets."""

from __future__ import annotations

from PyQt6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QWidget, QPushButton
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtProperty
from PyQt6.QtGui import QColor, QPainter, QLinearGradient, QPainterPath

from rootcause.ui.theme import Colors, Radius


class Card(QFrame):
    """Elevated glass-style card container."""

    def __init__(self, title: str = "", variant: str = "default",
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("card")
        bg = Colors.BG_TERTIARY
        if variant == "accent":
            bg = Colors.ACCENT_MUTED
        elif variant == "elevated":
            bg = Colors.BG_ELEVATED

        self.setStyleSheet(f"""
            QFrame#card {{
                background-color: {bg};
                border: none;
                border-radius: {Radius.LG}px;
            }}
        """)

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(24, 20, 24, 20)
        self._layout.setSpacing(14)

        if title:
            header = QHBoxLayout()
            title_label = QLabel(title.upper())
            title_label.setObjectName("cardTitle")
            title_label.setStyleSheet(f"""
                color: {Colors.TEXT_MUTED};
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 1.2px;
            """)
            header.addWidget(title_label)
            header.addStretch()
            self._layout.addLayout(header)

    def add_widget(self, widget: QWidget) -> None:
        self._layout.addWidget(widget)

    def add_layout(self, layout) -> None:
        self._layout.addLayout(layout)


class MetricCard(QFrame):
    """Dashboard metric with icon accent and animated hover."""

    ICONS = {"CPU": "⚡", "Memory": "◫", "Disk": "▤", "Network": "⬡", "default": "●"}

    def __init__(self, label: str, value: str = "—", color: str = "",
                 icon: str = "", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._accent = color or Colors.ACCENT
        self.setObjectName("metricCard")
        self.setMinimumHeight(110)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._apply_style(False)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(8)

        top = QHBoxLayout()
        icon_char = icon or self.ICONS.get(label.split()[0], self.ICONS["default"])
        self._icon_label = QLabel(icon_char)
        self._icon_label.setFixedSize(32, 32)
        self._icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._update_icon_style()
        top.addWidget(self._icon_label)
        top.addStretch()
        layout.addLayout(top)

        self._value_label = QLabel(value)
        self._value_label.setObjectName("metricValue")
        if color:
            self._value_label.setStyleSheet(f"color: {color};")
        layout.addWidget(self._value_label)

        label_widget = QLabel(label.upper())
        label_widget.setObjectName("metricLabel")
        layout.addWidget(label_widget)

    def _update_icon_style(self) -> None:
        c = self._accent
        self._icon_label.setStyleSheet(f"""
            background-color: {c}18;
            color: {c};
            border-radius: 8px;
            font-size: 14px;
        """)

    def _apply_style(self, hover: bool) -> None:
        bg = Colors.BG_ELEVATED if hover else Colors.BG_TERTIARY
        self.setStyleSheet(f"""
            QFrame#metricCard {{
                background-color: {bg};
                border: none;
                border-radius: {Radius.LG}px;
            }}
        """)

    def enterEvent(self, event) -> None:
        self._apply_style(True)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._apply_style(False)
        super().leaveEvent(event)

    def set_value(self, value: str, color: str = "") -> None:
        self._value_label.setText(value)
        if color:
            self._value_label.setStyleSheet(f"color: {color};")
            self._accent = color
            self._update_icon_style()


class StatusBadge(QLabel):
    """Pill status indicator with glow."""

    STYLES = {
        "success": (Colors.SUCCESS, Colors.SUCCESS_MUTED),
        "warning": (Colors.WARNING, Colors.WARNING_MUTED),
        "error": (Colors.ERROR, Colors.ERROR_MUTED),
        "info": (Colors.INFO, Colors.INFO_MUTED),
        "neutral": (Colors.TEXT_SECONDARY, Colors.BG_ELEVATED),
        "critical": (Colors.ERROR, Colors.ERROR_MUTED),
    }

    def __init__(self, text: str, status: str = "neutral",
                 parent: QWidget | None = None) -> None:
        super().__init__(text, parent)
        fg, bg = self.STYLES.get(status, self.STYLES["neutral"])
        self.setStyleSheet(f"""
            QLabel {{
                background-color: {bg};
                color: {fg};
                border: none;
                border-radius: 20px;
                padding: 5px 12px;
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 0.5px;
            }}
        """)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)


class InfoRow(QWidget):
    """Refined key-value row with dot indicator."""

    def __init__(self, key: str, value: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 6, 0, 6)

        key_label = QLabel(key)
        key_label.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 12px; font-weight: 500;")
        key_label.setFixedWidth(140)
        layout.addWidget(key_label)

        value_label = QLabel(value)
        value_label.setStyleSheet(f"""
            color: {Colors.TEXT_PRIMARY};
            font-size: 13px;
            font-weight: 500;
        """)
        value_label.setWordWrap(True)
        layout.addWidget(value_label, 1)


class WorkflowTile(QPushButton):
    """Clickable workflow selection tile."""

    def __init__(self, title: str, description: str, parent=None) -> None:
        super().__init__(parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setText(f"{title}\n{description}")
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {Colors.BG_ELEVATED};
                color: {Colors.TEXT_PRIMARY};
                border: none;
                border-radius: 12px;
                padding: 14px 16px;
                font-size: 13px;
                font-weight: 600;
                text-align: left;
            }}
            QPushButton:hover {{
                background-color: {Colors.BG_HOVER};
                color: {Colors.ACCENT_LIGHT};
            }}
        """)


class SubcategoryChip(QPushButton):
    """Troubleshooting center issue chip."""

    def __init__(self, label: str, parent=None) -> None:
        super().__init__(label, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {Colors.BG_ELEVATED};
                color: {Colors.TEXT_SECONDARY};
                border: none;
                border-radius: 10px;
                padding: 10px 16px;
                font-size: 12px;
                font-weight: 500;
            }}
            QPushButton:hover {{
                background-color: {Colors.ACCENT_MUTED};
                color: {Colors.ACCENT_LIGHT};
            }}
        """)


class HeroCard(QFrame):
    """Large feature card with gradient accent strip."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("heroCard")
        self.setStyleSheet(f"""
            QFrame#heroCard {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {Colors.BG_ELEVATED}, stop:1 {Colors.BG_TERTIARY});
                border: none;
                border-radius: {Radius.XL}px;
            }}
        """)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(28, 24, 28, 24)
        self._layout.setSpacing(12)

    def add_widget(self, widget: QWidget) -> None:
        self._layout.addWidget(widget)

    def add_layout(self, layout) -> None:
        self._layout.addLayout(layout)
