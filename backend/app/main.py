from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1 import projects,books,tasks,approvals
from app.websocket import router as ws_router

app=FastAPI(title=settings.app_name,version="0.1.0")
app.add_middleware(CORSMiddleware,allow_origins=settings.allowed_origins,allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
Path(settings.data_dir).mkdir(parents=True,exist_ok=True)
for router in [projects.router,books.router,tasks.router,approvals.router]:
    app.include_router(router,prefix="/api/v1")
app.include_router(ws_router)
@app.get("/api/v1/health")
def health(): return {"status":"ok","app":settings.app_name,"version":"0.1.0"}
