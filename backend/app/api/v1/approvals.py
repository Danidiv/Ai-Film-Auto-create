from datetime import datetime, timezone
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models import Approval, ApprovalStatus, Project
from app.schemas import ApprovalCreate, ApprovalOut, ApprovalFeedback

router=APIRouter(prefix="/approvals",tags=["approvals"])
@router.post("",response_model=ApprovalOut,status_code=201)
def create(payload: ApprovalCreate,db:Session=Depends(get_db)):
    if not db.get(Project,payload.project_id): raise HTTPException(404,"Project not found")
    obj=Approval(**payload.model_dump()); db.add(obj); db.commit(); db.refresh(obj); return obj
@router.get("",response_model=list[ApprovalOut])
def listing(db:Session=Depends(get_db)):
    return list(db.scalars(select(Approval).order_by(Approval.created_at.desc())).all())
def decide(aid:UUID,status:ApprovalStatus,payload:ApprovalFeedback,db:Session):
    obj=db.get(Approval,aid)
    if not obj: raise HTTPException(404,"Approval not found")
    if obj.status != ApprovalStatus.pending: raise HTTPException(409,"Already reviewed")
    obj.status=status; obj.feedback=payload.feedback; obj.reviewed_at=datetime.now(timezone.utc)
    db.commit(); db.refresh(obj); return obj
@router.post("/{aid}/approve",response_model=ApprovalOut)
def approve(aid:UUID,payload:ApprovalFeedback,db:Session=Depends(get_db)):
    return decide(aid,ApprovalStatus.approved,payload,db)
@router.post("/{aid}/reject",response_model=ApprovalOut)
def reject(aid:UUID,payload:ApprovalFeedback,db:Session=Depends(get_db)):
    return decide(aid,ApprovalStatus.rejected,payload,db)
@router.post("/{aid}/revision",response_model=ApprovalOut)
def revision(aid:UUID,payload:ApprovalFeedback,db:Session=Depends(get_db)):
    if not payload.feedback: raise HTTPException(422,"Revision feedback required")
    return decide(aid,ApprovalStatus.revision_requested,payload,db)
