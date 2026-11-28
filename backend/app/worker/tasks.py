from uuid import UUID
from app.worker.celery_app import celery_app
from app.database.connection import SessionLocal
from app.database.models import Job, TaskLog, JobStatus

@celery_app.task(name="phase1.demo_task")
def demo_task(job_id:str):
    db=SessionLocal()
    try:
        job=db.get(Job,UUID(job_id))
        if not job: return {"ok":False,"error":"job not found"}
        job.status=JobStatus.running; job.progress=15
        db.add(TaskLog(job_id=job.id,message="Demo task started")); db.commit()
        job.progress=60; db.add(TaskLog(job_id=job.id,message="Worker is processing")); db.commit()
        job.progress=100; job.status=JobStatus.completed
        db.add(TaskLog(job_id=job.id,message="Demo task completed")); db.commit()
        return {"ok":True,"job_id":job_id}
    except Exception as exc:
        db.rollback()
        job=db.get(Job,UUID(job_id))
        if job:
            job.status=JobStatus.failed; job.error_message=str(exc)
            db.add(TaskLog(job_id=job.id,level="error",message=str(exc))); db.commit()
        raise
    finally: db.close()
