import uuid
from pathlib import Path
from uuid import UUID
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.core.config import settings
from app.database.connection import get_db
from app.database.models import Book, Project
from app.schemas import BookOut

router=APIRouter(prefix="/books", tags=["books"])
ALLOWED={".pdf",".docx",".epub",".txt"}
@router.post("/upload", response_model=BookOut, status_code=201)
async def upload(project_id: UUID=Form(...), file: UploadFile=File(...), db: Session=Depends(get_db)):
    if not db.get(Project, project_id): raise HTTPException(404,"Project not found")
    filename=Path(file.filename or "upload").name
    suffix=Path(filename).suffix.lower()
    if suffix not in ALLOWED: raise HTTPException(415,"Supported: PDF, DOCX, EPUB, TXT")
    data=await file.read(settings.max_upload_size_mb*1024*1024+1)
    if not data: raise HTTPException(400,"Empty file")
    if len(data)>settings.max_upload_size_mb*1024*1024: raise HTTPException(413,"Upload too large")
    folder=settings.data_dir.resolve()/"books"/str(project_id)
    folder.mkdir(parents=True,exist_ok=True)
    target=folder/f"{uuid.uuid4().hex}{suffix}"; target.write_bytes(data)
    obj=Book(project_id=project_id,filename=filename,file_path=str(target),file_format=suffix[1:],file_size=len(data))
    db.add(obj); db.commit(); db.refresh(obj); return obj
@router.get("/{book_id}", response_model=BookOut)
def detail(book_id: UUID, db: Session=Depends(get_db)):
    obj=db.get(Book,book_id)
    if not obj: raise HTTPException(404,"Book not found")
    return obj
