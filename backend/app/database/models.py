import enum, uuid
from datetime import datetime, timezone
from sqlalchemy import String, Text, Integer, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base

def now_utc():
    return datetime.now(timezone.utc)

class ProjectStatus(str, enum.Enum):
    draft="draft"; active="active"; paused="paused"; completed="completed"; archived="archived"
class JobStatus(str, enum.Enum):
    queued="queued"; running="running"; completed="completed"; failed="failed"; cancelled="cancelled"
class ApprovalStatus(str, enum.Enum):
    pending="pending"; approved="approved"; rejected="rejected"; revision_requested="revision_requested"

class Project(Base):
    __tablename__="projects"
    id: Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str]=mapped_column(String(200), nullable=False)
    description: Mapped[str|None]=mapped_column(Text)
    visual_style: Mapped[str]=mapped_column(String(40), default="cinematic")
    target_duration: Mapped[int]=mapped_column(Integer, default=300)
    status: Mapped[ProjectStatus]=mapped_column(Enum(ProjectStatus), default=ProjectStatus.draft)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True), default=now_utc)
    updated_at: Mapped[datetime]=mapped_column(DateTime(timezone=True), default=now_utc, onupdate=now_utc)
    books: Mapped[list["Book"]]=relationship(back_populates="project", cascade="all, delete-orphan")
    jobs: Mapped[list["Job"]]=relationship(back_populates="project", cascade="all, delete-orphan")

class Book(Base):
    __tablename__="books"
    id: Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID]=mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    filename: Mapped[str]=mapped_column(String(255))
    file_path: Mapped[str]=mapped_column(Text)
    file_format: Mapped[str]=mapped_column(String(20))
    file_size: Mapped[int]=mapped_column(Integer)
    processing_status: Mapped[str]=mapped_column(String(30), default="uploaded")
    uploaded_at: Mapped[datetime]=mapped_column(DateTime(timezone=True), default=now_utc)
    project: Mapped["Project"]=relationship(back_populates="books")

class Job(Base):
    __tablename__="jobs"
    id: Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID]=mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    celery_task_id: Mapped[str|None]=mapped_column(String(100), index=True)
    job_type: Mapped[str]=mapped_column(String(60))
    status: Mapped[JobStatus]=mapped_column(Enum(JobStatus), default=JobStatus.queued, index=True)
    progress: Mapped[int]=mapped_column(Integer, default=0)
    error_message: Mapped[str|None]=mapped_column(Text)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True), default=now_utc)
    updated_at: Mapped[datetime]=mapped_column(DateTime(timezone=True), default=now_utc, onupdate=now_utc)
    project: Mapped["Project"]=relationship(back_populates="jobs")

class TaskLog(Base):
    __tablename__="task_logs"
    id: Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID]=mapped_column(ForeignKey("jobs.id", ondelete="CASCADE"), index=True)
    level: Mapped[str]=mapped_column(String(20), default="info")
    message: Mapped[str]=mapped_column(Text)
    metadata_json: Mapped[dict]=mapped_column("metadata", JSON, default=dict)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True), default=now_utc)

class Approval(Base):
    __tablename__="approvals"
    id: Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID]=mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    approval_type: Mapped[str]=mapped_column(String(60))
    status: Mapped[ApprovalStatus]=mapped_column(Enum(ApprovalStatus), default=ApprovalStatus.pending)
    feedback: Mapped[str|None]=mapped_column(Text)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True), default=now_utc)
    reviewed_at: Mapped[datetime|None]=mapped_column(DateTime(timezone=True))
