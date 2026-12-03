from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import DateTime, ForeignKey, Numeric, String, Text, UniqueConstraint, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db import Base

def utcnow():
    return datetime.now(timezone.utc)

class Process(Base):
    __tablename__ = "processes"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    budget: Mapped[Decimal] = mapped_column(Numeric(16, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="EUR")
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="draft")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    projects: Mapped[list["Project"]] = relationship(back_populates="process", cascade="all, delete-orphan")
    ballots: Mapped[list["Ballot"]] = relationship(back_populates="process", cascade="all, delete-orphan")

class Project(Base):
    __tablename__ = "projects"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    process_id: Mapped[str] = mapped_column(ForeignKey("processes.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    cost: Mapped[Decimal] = mapped_column(Numeric(16, 2), nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False, default="other")
    size_class: Mapped[str] = mapped_column(String(16), nullable=False, default="medium")
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    process: Mapped[Process] = relationship(back_populates="projects")

class Ballot(Base):
    __tablename__ = "ballots"
    __table_args__ = (UniqueConstraint("process_id", "voter_key", name="uq_ballot_process_voter"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    process_id: Mapped[str] = mapped_column(ForeignKey("processes.id"), nullable=False, index=True)
    voter_key: Mapped[str] = mapped_column(String(128), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    process: Mapped[Process] = relationship(back_populates="ballots")
    approvals: Mapped[list["Approval"]] = relationship(back_populates="ballot", cascade="all, delete-orphan")

class Approval(Base):
    __tablename__ = "approvals"
    __table_args__ = (UniqueConstraint("ballot_id", "project_id", name="uq_approval_ballot_project"),)
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    ballot_id: Mapped[str] = mapped_column(ForeignKey("ballots.id"), nullable=False, index=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False, index=True)
    ballot: Mapped[Ballot] = relationship(back_populates="approvals")


class AuditRun(Base):
    __tablename__ = "audit_runs"
    __table_args__ = (UniqueConstraint("process_id", name="uq_audit_run_process"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    process_id: Mapped[str] = mapped_column(ForeignKey("processes.id"), nullable=False, index=True)
    algorithm_id: Mapped[str] = mapped_column(String(64), nullable=False)
    algorithm_version: Mapped[str] = mapped_column(String(64), nullable=False)
    snapshot_json: Mapped[str] = mapped_column(Text, nullable=False)
    snapshot_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    result_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    result_json: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
