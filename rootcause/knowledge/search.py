"""Knowledge base search functionality."""

from __future__ import annotations

from rootcause.database.session import get_session
from rootcause.database.repositories import KnowledgeRepository
from rootcause.database.models import KnowledgeArticle


class KnowledgeSearch:
    def search(self, query: str, limit: int = 50) -> list[KnowledgeArticle]:
        session = get_session()
        repo = KnowledgeRepository(session)
        if not query.strip():
            return repo.get_all()
        return repo.search(query, limit)

    def get_by_category(self, category: str) -> list[KnowledgeArticle]:
        session = get_session()
        repo = KnowledgeRepository(session)
        return repo.get_by_category(category)

    def get_categories(self) -> list[str]:
        session = get_session()
        articles = KnowledgeRepository(session).get_all()
        return sorted(set(a.category for a in articles if a.category))
