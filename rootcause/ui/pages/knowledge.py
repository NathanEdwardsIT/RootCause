"""Knowledge Base page."""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QHBoxLayout, QVBoxLayout, QLineEdit, QLabel, QListWidget,
    QListWidgetItem, QTextEdit,
)

from rootcause.knowledge.search import KnowledgeSearch
from rootcause.ui.pages.base_page import BasePage
from rootcause.ui.widgets.cards import Card, StatusBadge
from rootcause.ui.theme import Colors


class KnowledgePage(BasePage):
    def __init__(self, app_controller, parent=None) -> None:
        super().__init__(app_controller, parent)
        self._search = KnowledgeSearch()
        self._build_ui()

    def _build_ui(self) -> None:
        self.add_page_header("Knowledge Base", "Searchable troubleshooting database")

        search_row = QHBoxLayout()
        self._search_input = QLineEdit()
        self._search_input.setPlaceholderText("Search issues, symptoms, causes, resolutions...")
        self._search_input.returnPressed.connect(self._do_search)
        search_row.addWidget(self._search_input, 1)
        self._layout.addLayout(search_row)

        content = QHBoxLayout()
        content.setSpacing(16)

        list_card = Card("Articles")
        list_card.setFixedWidth(320)
        self._article_list = QListWidget()
        self._article_list.setStyleSheet("border: none; background: transparent;")
        self._article_list.currentRowChanged.connect(self._on_article_selected)
        list_card.add_widget(self._article_list)
        content.addWidget(list_card)

        self._detail_card = Card("Article Details")
        self._detail_layout = QVBoxLayout()

        self._article_title = QLabel("")
        self._article_title.setStyleSheet(f"font-size: 18px; font-weight: 700; color: {Colors.TEXT_PRIMARY};")
        self._article_title.setWordWrap(True)
        self._detail_layout.addWidget(self._article_title)

        self._article_meta = QHBoxLayout()
        self._detail_layout.addLayout(self._article_meta)

        for section, attr in [
            ("Symptoms", "_symptoms_text"),
            ("Common Causes", "_causes_text"),
            ("Resolution Steps", "_resolution_text"),
        ]:
            lbl = QLabel(section)
            lbl.setStyleSheet(f"font-size: 13px; font-weight: 600; color: {Colors.ACCENT}; margin-top: 8px;")
            self._detail_layout.addWidget(lbl)
            text = QTextEdit()
            text.setReadOnly(True)
            text.setMaximumHeight(120)
            text.setStyleSheet(f"""
                QTextEdit {{
                    background-color: {Colors.BG_TERTIARY};
                    border: none;
                    border-radius: 8px;
                    font-size: 12px;
                }}
            """)
            setattr(self, attr, text)
            self._detail_layout.addWidget(text)

        self._detail_card.add_layout(self._detail_layout)
        content.addWidget(self._detail_card, 1)

        self._layout.addLayout(content)
        self._articles = []
        self._do_search()

    def search(self, query: str) -> None:
        self._search_input.setText(query)
        self._do_search()

    def _do_search(self) -> None:
        query = self._search_input.text().strip()
        self._articles = self._search.search(query)
        self._article_list.clear()
        for article in self._articles:
            item = QListWidgetItem(article.title)
            item.setData(256, article.id)
            self._article_list.addItem(item)

    def _on_article_selected(self, row: int) -> None:
        if row < 0 or row >= len(self._articles):
            return
        article = self._articles[row]
        self._article_title.setText(article.title)

        while self._article_meta.count():
            item = self._article_meta.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if article.category:
            self._article_meta.addWidget(StatusBadge(article.category, "info"))
        if article.subcategory:
            self._article_meta.addWidget(StatusBadge(article.subcategory, "neutral"))
        self._article_meta.addStretch()

        self._symptoms_text.setPlainText(article.symptoms or "")
        self._causes_text.setPlainText(article.common_causes or "")
        self._resolution_text.setPlainText(article.resolution_steps or "")
