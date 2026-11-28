from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models import Project
from app.schemas import ProjectCreate, ProjectUpdate, ProjectOut

router=APIRouter(prefix="/projects", tags=["projects"])
@router.post("", response_model=ProjectOut, status_code=201)
def create(payload: ProjectCreate, db: Session=Depends(get_db)):
    obj=Project(**payload.model_dump()); db.add(obj); db.commit(); db.refresh(obj); return obj
@router.get("", response_model=list[ProjectOut])
def listing(db: Session=Depends(get_db)):
    return list(db.scalars(select(Project).order_by(Project.created_at.desc())).all())
@router.get("/{project_id}", response_model=ProjectOut)
def detail(project_id: UUID, db: Session=Depends(get_db)):
    obj=db.get(Project, project_id)
    if not obj: raise HTTPException(404, "Project not found")
    return obj
@router.patch("/{project_id}", response_model=ProjectOut)
def update(project_id: UUID, payload: ProjectUpdate, db: Session=Depends(get_db)):
    obj=db.get(Project, project_id)
    if not obj: raise HTTPException(404, "Project not found")
    for k,v in payload.model_dump(exclude_unset=True).items(): setattr(obj,k,v)
    db.commit(); db.refresh(obj); return obj
@router.delete("/{project_id}", status_code=204)
def delete(project_id: UUID, db: Session=Depends(get_db)):
    obj=db.get(Project, project_id)
    if not obj: raise HTTPException(404, "Project not found")
    db.delete(obj); db.commit(); return Response(status_code=204)
