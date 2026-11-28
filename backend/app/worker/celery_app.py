from celery import Celery
from app.core.config import settings
celery_app=Celery("ai_movie_studio",broker=settings.redis_url,backend=settings.redis_url,include=["app.worker.tasks"])
celery_app.conf.update(task_track_started=True,result_expires=3600,task_serializer="json",accept_content=["json"],result_serializer="json",timezone="UTC",enable_utc=True)
