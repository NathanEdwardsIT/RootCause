"""SQLAlchemy ORM models."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, JSON,
    create_engine,
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class DiagnosticSession(Base):
    __tablename__ = "diagnostic_sessions"

    id = Column(Integer, primary_key=True)
    category = Column(String(128), nullable=False)
    subcategory = Column(String(128))
    status = Column(String(32), default="in_progress")
    confidence_score = Column(Float, default=0.0)
    root_cause = Column(Text)
    evidence = Column(JSON, default=dict)
    resolutions = Column(JSON, default=list)
    created_at = Column(DateTime, default=_utcnow)
    completed_at = Column(DateTime)
    workflow_path = Column(JSON, default=list)

    findings = relationship("Finding", back_populates="session", cascade="all, delete-orphan")


class Finding(Base):
    __tablename__ = "findings"

    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey("diagnostic_sessions.id"), nullable=False)
    title = Column(String(256), nullable=False)
    description = Column(Text)
    severity = Column(String(32), default="info")
    evidence = Column(JSON, default=dict)
    confidence = Column(Float, default=0.0)
    created_at = Column(DateTime, default=_utcnow)

    session = relationship("DiagnosticSession", back_populates="findings")


class SystemSnapshot(Base):
    __tablename__ = "system_snapshots"

    id = Column(Integer, primary_key=True)
    data = Column(JSON, nullable=False)
    health_score = Column(Float)
    health_breakdown = Column(JSON, default=dict)
    created_at = Column(DateTime, default=_utcnow)


class RepairAction(Base):
    __tablename__ = "repair_actions"

    id = Column(Integer, primary_key=True)
    repair_id = Column(String(64), nullable=False)
    name = Column(String(256), nullable=False)
    status = Column(String(32), default="pending")
    output = Column(Text)
    risk_level = Column(String(32))
    executed_at = Column(DateTime)
    created_at = Column(DateTime, default=_utcnow)


class KnowledgeArticle(Base):
    __tablename__ = "knowledge_articles"

    id = Column(Integer, primary_key=True)
    title = Column(String(256), nullable=False, index=True)
    category = Column(String(128), index=True)
    subcategory = Column(String(128))
    symptoms = Column(Text)
    common_causes = Column(Text)
    resolution_steps = Column(Text)
    related_issues = Column(JSON, default=list)
    tags = Column(JSON, default=list)
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True)
    title = Column(String(256), nullable=False)
    file_path = Column(String(512))
    health_score = Column(Float)
    issues_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=_utcnow)
