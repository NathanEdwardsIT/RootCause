"""Premium dark theme — Linear × Arc × Windows 11 aesthetic."""

from __future__ import annotations

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QPalette, QColor, QFont
from PyQt6.QtCore import Qt


class Colors:
    # Base surfaces
    BG_PRIMARY = "#08080c"
    BG_SECONDARY = "#0e0e14"
    BG_TERTIARY = "#14141c"
    BG_ELEVATED = "#1a1a26"
    BG_HOVER = "#222230"
    BG_ACTIVE = "#2a2a3a"
    BG_GLASS = "#12121aee"

    # Accent spectrum
    ACCENT = "#8b5cf6"
    ACCENT_LIGHT = "#a78bfa"
    ACCENT_DARK = "#6d28d9"
    ACCENT_GLOW = "#8b5cf640"
    ACCENT_MUTED = "#8b5cf618"
    ACCENT_BORDER = "#8b5cf633"

    CYAN = "#22d3ee"
    CYAN_MUTED = "#22d3ee18"
    PINK = "#f472b6"
    BLUE = "#60a5fa"

    # Text
    TEXT_PRIMARY = "#f4f4f5"
    TEXT_SECONDARY = "#a1a1aa"
    TEXT_MUTED = "#52525b"
    TEXT_DIM = "#3f3f46"

    # Borders
    BORDER = "#ffffff0a"
    BORDER_LIGHT = "#ffffff14"
    BORDER_ACCENT = "#8b5cf630"

    # Semantic
    SUCCESS = "#34d399"
    SUCCESS_MUTED = "#34d39918"
    WARNING = "#fbbf24"
    WARNING_MUTED = "#fbbf2418"
    ERROR = "#f87171"
    ERROR_MUTED = "#f8717118"
    INFO = "#60a5fa"
    INFO_MUTED = "#60a5fa18"

    SCORE_EXCELLENT = "#34d399"
    SCORE_GOOD = "#a3e635"
    SCORE_FAIR = "#fbbf24"
    SCORE_POOR = "#fb923c"
    SCORE_CRITICAL = "#f87171"

    # Gradients (for QPainter)
    GRADIENT_START = "#8b5cf6"
    GRADIENT_END = "#22d3ee"


class Radius:
    SM = 8
    MD = 12
    LG = 16
    XL = 20


class Spacing:
    PAGE = 40
    CARD = 24
    SECTION = 20


STYLESHEET = f"""
* {{
    font-family: "Segoe UI Variable", "Segoe UI", "Inter", system-ui, sans-serif;
    outline: none;
}}

QMainWindow {{
    background-color: {Colors.BG_PRIMARY};
}}

QWidget {{
    color: {Colors.TEXT_PRIMARY};
    background-color: transparent;
}}

QScrollArea {{
    border: none;
    background-color: transparent;
}}

QScrollBar:vertical {{
    background: transparent;
    width: 6px;
    margin: 4px 2px;
}}
QScrollBar::handle:vertical {{
    background: {Colors.BG_HOVER};
    border-radius: 3px;
    min-height: 40px;
}}
QScrollBar::handle:vertical:hover {{
    background: {Colors.ACCENT_BORDER};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    height: 0; background: none;
}}

QScrollBar:horizontal {{
    background: transparent;
    height: 6px;
}}
QScrollBar::handle:horizontal {{
    background: {Colors.BG_HOVER};
    border-radius: 3px;
}}

QPushButton {{
    background-color: {Colors.BG_ELEVATED};
    color: {Colors.TEXT_PRIMARY};
    border: none;
    border-radius: 10px;
    padding: 10px 18px;
    font-size: 13px;
    font-weight: 500;
}}
QPushButton:hover {{
    background-color: {Colors.BG_HOVER};
}}
QPushButton:pressed {{
    background-color: {Colors.BG_ACTIVE};
}}
QPushButton:disabled {{
    color: {Colors.TEXT_MUTED};
    background-color: {Colors.BG_TERTIARY};
    border-color: {Colors.BORDER};
}}
QPushButton#primary {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {Colors.ACCENT_DARK}, stop:0.5 {Colors.ACCENT}, stop:1 #7c3aed);
    border: none;
    color: #ffffff;
    font-weight: 600;
    padding: 11px 22px;
}}
QPushButton#primary:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {Colors.ACCENT}, stop:0.5 {Colors.ACCENT_LIGHT}, stop:1 {Colors.ACCENT});
}}
QPushButton#primary:pressed {{
    background: {Colors.ACCENT_DARK};
}}
QPushButton#ghost {{
    background: transparent;
    border: none;
    color: {Colors.TEXT_SECONDARY};
}}
QPushButton#ghost:hover {{
    background: {Colors.BG_ELEVATED};
    color: {Colors.TEXT_PRIMARY};
}}
QPushButton#danger {{
    background-color: {Colors.ERROR_MUTED};
    border: none;
    color: {Colors.ERROR};
}}

QLineEdit, QTextEdit, QPlainTextEdit {{
    background-color: {Colors.BG_TERTIARY};
    color: {Colors.TEXT_PRIMARY};
    border: none;
    border-radius: 10px;
    padding: 10px 14px;
    font-size: 13px;
    selection-background-color: {Colors.ACCENT};
    selection-color: white;
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
    background-color: {Colors.BG_ELEVATED};
}}

QComboBox {{
    background-color: {Colors.BG_TERTIARY};
    color: {Colors.TEXT_PRIMARY};
    border: none;
    border-radius: 10px;
    padding: 8px 14px;
    font-size: 13px;
}}
QComboBox::drop-down {{
    border: none;
    width: 28px;
}}
QComboBox QAbstractItemView {{
    background-color: {Colors.BG_ELEVATED};
    color: {Colors.TEXT_PRIMARY};
    border: none;
    border-radius: 10px;
    padding: 4px;
    selection-background-color: {Colors.ACCENT_MUTED};
    selection-color: {Colors.ACCENT_LIGHT};
}}

QListWidget, QTreeWidget, QTableWidget {{
    background-color: {Colors.BG_TERTIARY};
    border: none;
    border-radius: 14px;
    padding: 6px;
    gridline-color: transparent;
    outline: none;
    show-decoration-selected: 0;
}}
QListWidget::item, QTreeWidget::item {{
    padding: 10px 14px;
    border-radius: 8px;
    margin: 2px 4px;
    border: none;
}}
QListWidget::item:selected, QTreeWidget::item:selected {{
    background-color: {Colors.ACCENT_MUTED};
    color: {Colors.ACCENT_LIGHT};
}}
QListWidget::item:hover, QTreeWidget::item:hover {{
    background-color: {Colors.BG_HOVER};
}}
QTableWidget {{
    alternate-background-color: {Colors.BG_ELEVATED};
}}
QTableWidget::item {{
    padding: 8px 12px;
    border: none;
}}
QTableWidget::item:selected {{
    background-color: {Colors.ACCENT_MUTED};
    color: {Colors.TEXT_PRIMARY};
}}

QHeaderView::section {{
    background-color: transparent;
    color: {Colors.TEXT_MUTED};
    border: none;
    padding: 10px 12px;
    font-weight: 600;
    font-size: 10px;
    letter-spacing: 1px;
}}

QProgressBar {{
    background-color: {Colors.BG_TERTIARY};
    border: none;
    border-radius: 4px;
    min-height: 6px;
    max-height: 6px;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {Colors.ACCENT}, stop:1 {Colors.CYAN});
    border-radius: 4px;
}}

QTabWidget::pane {{
    border: none;
    border-radius: 14px;
    background-color: {Colors.BG_TERTIARY};
    top: -1px;
}}
QTabBar {{
    background: transparent;
}}
QTabBar::tab {{
    background-color: transparent;
    color: {Colors.TEXT_MUTED};
    padding: 10px 20px;
    border-bottom: 2px solid transparent;
    font-weight: 500;
    font-size: 13px;
    margin-right: 4px;
}}
QTabBar::tab:hover {{
    color: {Colors.TEXT_SECONDARY};
}}
QTabBar::tab:selected {{
    color: {Colors.ACCENT_LIGHT};
    border-bottom: none;
}}

QToolTip {{
    background-color: {Colors.BG_ELEVATED};
    color: {Colors.TEXT_PRIMARY};
    border: none;
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 12px;
}}

QLabel#pageTitle {{
    font-size: 28px;
    font-weight: 700;
    color: {Colors.TEXT_PRIMARY};
    letter-spacing: -0.5px;
}}
QLabel#pageSubtitle {{
    font-size: 14px;
    color: {Colors.TEXT_SECONDARY};
    font-weight: 400;
}}
QLabel#cardTitle {{
    font-size: 13px;
    font-weight: 600;
    color: {Colors.TEXT_SECONDARY};
    letter-spacing: 0.3px;
}}
QLabel#metricValue {{
    font-size: 32px;
    font-weight: 700;
    color: {Colors.TEXT_PRIMARY};
    letter-spacing: -1px;
}}
QLabel#metricLabel {{
    font-size: 11px;
    font-weight: 600;
    color: {Colors.TEXT_MUTED};
    letter-spacing: 1.2px;
}}
QLabel#sectionLabel {{
    font-size: 10px;
    font-weight: 700;
    color: {Colors.TEXT_MUTED};
    letter-spacing: 1.5px;
}}
"""


def apply_theme(app: QApplication) -> None:
    app.setStyle("Fusion")
    app.setStyleSheet(STYLESHEET)

    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(Colors.BG_PRIMARY))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(Colors.TEXT_PRIMARY))
    palette.setColor(QPalette.ColorRole.Base, QColor(Colors.BG_TERTIARY))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(Colors.BG_ELEVATED))
    palette.setColor(QPalette.ColorRole.Text, QColor(Colors.TEXT_PRIMARY))
    palette.setColor(QPalette.ColorRole.Button, QColor(Colors.BG_ELEVATED))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(Colors.TEXT_PRIMARY))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(Colors.ACCENT))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#ffffff"))
    palette.setColor(QPalette.ColorRole.PlaceholderText, QColor(Colors.TEXT_MUTED))
    app.setPalette(palette)

    font = QFont("Segoe UI", 10)
    font.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
    app.setFont(font)
