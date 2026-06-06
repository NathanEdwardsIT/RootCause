"""Data access repositories."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session

from rootcause.database.models import (
    DiagnosticSession, Finding, SystemSnapshot, RepairAction,
    KnowledgeArticle, Report,
)


class DiagnosticRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create_session(self, category: str, subcategory: str = "") -> DiagnosticSession:
        ds = DiagnosticSession(category=category, subcategory=subcategory)
        self.session.add(ds)
        self.session.commit()
        return ds

    def update_session(self, ds: DiagnosticSession, **kwargs) -> DiagnosticSession:
        for key, value in kwargs.items():
            setattr(ds, key, value)
        self.session.commit()
        return ds

    def add_finding(self, session_id: int, title: str, description: str = "",
                    severity: str = "info", evidence: dict | None = None,
                    confidence: float = 0.0) -> Finding:
        finding = Finding(
            session_id=session_id, title=title, description=description,
            severity=severity, evidence=evidence or {}, confidence=confidence,
        )
        self.session.add(finding)
        self.session.commit()
        return finding

    def get_recent_sessions(self, limit: int = 10) -> list[DiagnosticSession]:
        return (
            self.session.query(DiagnosticSession)
            .order_by(DiagnosticSession.created_at.desc())
            .limit(limit)
            .all()
        )


class SnapshotRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def save(self, data: dict, health_score: float, breakdown: dict) -> SystemSnapshot:
        snap = SystemSnapshot(data=data, health_score=health_score, health_breakdown=breakdown)
        self.session.add(snap)
        self.session.commit()
        return snap

    def get_latest(self) -> Optional[SystemSnapshot]:
        return (
            self.session.query(SystemSnapshot)
            .order_by(SystemSnapshot.created_at.desc())
            .first()
        )

    def get_by_id(self, snapshot_id: int) -> Optional[SystemSnapshot]:
        return self.session.query(SystemSnapshot).filter(SystemSnapshot.id == snapshot_id).first()

    def list_recent(self, limit: int = 20) -> list[SystemSnapshot]:
        return (
            self.session.query(SystemSnapshot)
            .order_by(SystemSnapshot.created_at.desc())
            .limit(limit)
            .all()
        )


class KnowledgeRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def search(self, query: str, limit: int = 50) -> list[KnowledgeArticle]:
        q = f"%{query.lower()}%"
        return (
            self.session.query(KnowledgeArticle)
            .filter(
                KnowledgeArticle.title.ilike(q)
                | KnowledgeArticle.symptoms.ilike(q)
                | KnowledgeArticle.common_causes.ilike(q)
                | KnowledgeArticle.category.ilike(q)
            )
            .limit(limit)
            .all()
        )

    def get_by_category(self, category: str) -> list[KnowledgeArticle]:
        return (
            self.session.query(KnowledgeArticle)
            .filter(KnowledgeArticle.category == category)
            .all()
        )

    def get_all(self) -> list[KnowledgeArticle]:
        return self.session.query(KnowledgeArticle).all()

    def add(self, article: KnowledgeArticle) -> KnowledgeArticle:
        self.session.add(article)
        self.session.commit()
        return article

    def count(self) -> int:
        return self.session.query(KnowledgeArticle).count()


class ReportRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def save(self, title: str, file_path: str, health_score: float,
             issues_count: int) -> Report:
        report = Report(
            title=title, file_path=file_path,
            health_score=health_score, issues_count=issues_count,
        )
        self.session.add(report)
        self.session.commit()
        return report

    def get_all(self) -> list[Report]:
        return self.session.query(Report).order_by(Report.created_at.desc()).all()
