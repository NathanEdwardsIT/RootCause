"""Sidebar navigation."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QFrame, QSizePolicy,
)
from PyQt6.QtCore import pyqtSignal, Qt, QSize
from PyQt6.QtGui import QFont, QPainter, QLinearGradient, QColor, QPainterPath

from rootcause.ui.theme import Colors
from rootcause.config import APP_VERSION


NAV_SECTIONS = [
    ("OVERVIEW", [
        ("dashboard", "Dashboard", "◈", "#8b5cf6"),
        ("health", "System Health", "♥", "#f472b6"),
    ]),
    ("DIAGNOSE", [
        ("diagnostics", "Diagnostics", "◎", "#22d3ee"),
        ("troubleshooting", "Troubleshooting", "◉", "#60a5fa"),
        ("events", "Event Logs", "☰", "#a78bfa"),
    ]),
    ("ANALYZE", [
        ("hardware", "Hardware", "▣", "#a78bfa"),
        ("network", "Network", "⬡", "#34d399"),
    ]),
    ("TOOLS", [
        ("repair", "Software Repair", "⚙", "#fb923c"),
        ("reports", "Reports", "▤", "#818cf8"),
        ("history", "History", "◷", "#94a3b8"),
        ("knowledge", "Knowledge Base", "☷", "#2dd4bf"),
        ("settings", "Settings", "⊞", "#71717a"),
    ]),
]


class LogoMark(QWidget):
    """Gradient logo icon."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(36, 36)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        grad = QLinearGradient(0, 0, 36, 36)
        grad.setColorAt(0, QColor(Colors.ACCENT))
        grad.setColorAt(1, QColor(Colors.CYAN))
        path = QPainterPath()
        path.addRoundedRect(0, 0, 36, 36, 10, 10)
        painter.fillPath(path, grad)
        painter.setPen(QColor("#ffffff"))
        font = QFont("Segoe UI", 14, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(0, 0, 36, 36, Qt.AlignmentFlag.AlignCenter, "R")
        painter.end()


class NavButton(QPushButton):
    def __init__(self, page_id: str, label: str, icon: str, accent: str, parent=None) -> None:
        super().__init__(parent)
        self.page_id = page_id
        self._icon = icon
        self._accent = accent
        self._label_text = label
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(42)
        self.setText(f"   {label}")
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {Colors.TEXT_SECONDARY};
                border: none;
                border-radius: 10px;
                text-align: left;
                padding-left: 44px;
                font-size: 13px;
                font-weight: 500;
            }}
            QPushButton:hover {{
                background-color: {Colors.BG_HOVER};
                color: {Colors.TEXT_PRIMARY};
            }}
            QPushButton:checked {{
                background-color: {Colors.ACCENT_MUTED};
                color: {Colors.TEXT_PRIMARY};
                font-weight: 600;
            }}
        """)

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        # Icon badge
        x, y = 10, (self.height() - 24) // 2
        path = QPainterPath()
        path.addRoundedRect(x, y, 24, 24, 6, 6)
        color = QColor(self._accent)
        if self.isChecked():
            color.setAlpha(60)
        else:
            color.setAlpha(35)
        painter.fillPath(path, color)
        painter.setPen(QColor(self._accent if self.isChecked() else Colors.TEXT_MUTED))
        font = QFont("Segoe UI", 10)
        painter.setFont(font)
        painter.drawText(x, y, 24, 24, Qt.AlignmentFlag.AlignCenter, self._icon)
        painter.end()


class Sidebar(QFrame):
    page_changed = pyqtSignal(str)
    search_triggered = pyqtSignal(str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setFixedWidth(268)
        self.setObjectName("sidebar")
        self.setStyleSheet(f"""
            QFrame#sidebar {{
                background-color: {Colors.BG_SECONDARY};
                border: none;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 20, 16, 20)
        layout.setSpacing(6)

        # Brand
        brand = QHBoxLayout()
        brand.setSpacing(12)
        brand.addWidget(LogoMark())
        brand_col = QVBoxLayout()
        brand_col.setSpacing(0)
        logo = QLabel("RootCause")
        logo.setFont(QFont("Segoe UI", 17, QFont.Weight.Bold))
        logo.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; letter-spacing: -0.5px;")
        brand_col.addWidget(logo)
        tagline = QLabel("Diagnostic Platform")
        tagline.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 11px;")
        brand_col.addWidget(tagline)
        brand.addLayout(brand_col)
        brand.addStretch()
        layout.addLayout(brand)
        layout.addSpacing(20)

        # Search
        search_wrap = QFrame()
        search_wrap.setStyleSheet(f"""
            QFrame {{
                background-color: {Colors.BG_TERTIARY};
                border: none;
                border-radius: 10px;
            }}
        """)
        search_layout = QHBoxLayout(search_wrap)
        search_layout.setContentsMargins(12, 2, 12, 2)
        search_icon = QLabel("⌕")
        search_icon.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 14px;")
        search_icon.setFixedWidth(18)
        search_layout.addWidget(search_icon)
        self._search = QLineEdit()
        self._search.setPlaceholderText("Search...")
        self._search.setStyleSheet("""
            QLineEdit {
                background: transparent;
                border: none;
                padding: 8px 0;
                font-size: 13px;
            }
        """)
        self._search.returnPressed.connect(self._on_search)
        search_layout.addWidget(self._search)
        layout.addWidget(search_wrap)
        layout.addSpacing(16)

        # Nav sections
        self._buttons: dict[str, NavButton] = {}
        for section_name, items in NAV_SECTIONS:
            section = QLabel(section_name)
            section.setObjectName("sectionLabel")
            section.setStyleSheet(f"""
                color: {Colors.TEXT_MUTED};
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 1.5px;
                padding: 8px 8px 4px 8px;
            """)
            layout.addWidget(section)
            for page_id, label, icon, accent in items:
                btn = NavButton(page_id, label, icon, accent)
                btn.clicked.connect(lambda checked, pid=page_id: self._on_nav(pid))
                self._buttons[page_id] = btn
                layout.addWidget(btn)

        layout.addStretch()

        # Footer status
        footer = QFrame()
        footer.setStyleSheet(f"""
            QFrame {{
                background-color: {Colors.BG_TERTIARY};
                border: none;
                border-radius: 10px;
            }}
        """)
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(12, 10, 12, 10)
        dot = QLabel("●")
        dot.setStyleSheet(f"color: {Colors.SUCCESS}; font-size: 8px;")
        footer_layout.addWidget(dot)
        status = QLabel("System Ready")
        status.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 11px; font-weight: 500;")
        footer_layout.addWidget(status, 1)
        ver = QLabel(f"v{APP_VERSION}")
        ver.setStyleSheet(f"color: {Colors.TEXT_MUTED}; font-size: 10px;")
        footer_layout.addWidget(ver)
        layout.addWidget(footer)

        self._buttons["dashboard"].setChecked(True)

    def _on_nav(self, page_id: str) -> None:
        for pid, btn in self._buttons.items():
            btn.setChecked(pid == page_id)
        self.page_changed.emit(page_id)

    def _on_search(self) -> None:
        query = self._search.text().strip()
        if query:
            self.search_triggered.emit(query)

    def set_active(self, page_id: str) -> None:
        for pid, btn in self._buttons.items():
            btn.setChecked(pid == page_id)
