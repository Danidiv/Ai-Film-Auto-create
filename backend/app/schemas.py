from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field
from app.database.models import ProjectStatus, JobStatus, ApprovalStatus

class ProjectCreate(BaseModel):
    name: str=Field(min_length=1, max_length=200)
    description: str|None=None
    visual_style: str="cinematic"
    target_duration: int=Field(default=300, ge=1, le=86400)
class ProjectUpdate(BaseModel):
    name: str|None=Field(default=None, min_length=1, max_length=200)
    description: str|None=None
    visual_style: str|None=None
    target_duration: int|None=Field(default=None, ge=1, le=86400)
    status: ProjectStatus|None=None
class ProjectOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id: UUID; name: str; description: str|None; visual_style: str
    target_duration: int; status: ProjectStatus; created_at: datetime; updated_at: datetime
class BookOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id: UUID; project_id: UUID; filename: str; file_format: str; file_size: int
    processing_status: str; uploaded_at: datetime
class JobOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id: UUID; project_id: UUID; job_type: str; status: JobStatus; progress: int; error_message: str|None
class ApprovalCreate(BaseModel):
    project_id: UUID
    approval_type: str=Field(min_length=1, max_length=60)
class ApprovalOut(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id: UUID; project_id: UUID; approval_type: str; status: ApprovalStatus
    feedback: str|None; created_at: datetime; reviewed_at: datetime|None
class ApprovalFeedback(BaseModel):
    feedback: str|None=None
