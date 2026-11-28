from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models import Job, Project, TaskLog
from app.schemas import JobOut
from app.worker.tasks import demo_task

router=APIRouter(prefix="/tasks",tags=["tasks"])
@router.post("/demo",response_model=JobOut,status_code=202)
def start(project_id:UUID,db:Session=Depends(get_db)):
    if not db.get(Project,project_id): raise HTTPException(404,"Project not found")
    obj=Job(project_id=project_id,job_type="phase1_demo"); db.add(obj); db.commit(); db.refresh(obj)
    result=demo_task.delay(str(obj.id)); obj.celery_task_id=result.id; db.commit(); db.refresh(obj); return obj
@router.get("",response_model=list[JobOut])
def listing(db:Session=Depends(get_db)):
    return list(db.scalars(select(Job).order_by(Job.created_at.desc())).all())
@router.get("/{task_id}",response_model=JobOut)
def detail(task_id:UUID,db:Session=Depends(get_db)):
    obj=db.get(Job,task_id)
    if not obj: raise HTTPException(404,"Task not found")
    return obj
@router.get("/{task_id}/logs")
def logs(task_id:UUID,db:Session=Depends(get_db)):
    if not db.get(Job,task_id): raise HTTPException(404,"Task not found")
    rows=db.scalars(select(TaskLog).where(TaskLog.job_id==task_id).order_by(TaskLog.created_at)).all()
    return [{"id":str(x.id),"level":x.level,"message":x.message,"created_at":x.created_at} for x in rows]
