# AI Movie Studio — Phase 1 Starter

Local-first Windows starter: React + TypeScript frontend, FastAPI backend,
PostgreSQL, Redis/Celery infrastructure, project CRUD, book upload, task records,
approval endpoints, and a demo worker task.

## Requirements
- Windows 10 64-bit
- Python 3.11 x64
- Node.js 20+
- Docker Desktop (Linux containers)
- Git recommended

The NVIDIA GPU and 32 GB RAM are useful for later local AI/image workloads.
Phase 1 does not use the GPU. Cloud video generation is a later phase.

## Setup
1. Extract this folder, e.g. `C:\AI-Movie-Studio`.
2. In PowerShell at the project root:
   ```powershell
   Copy-Item .env.example .env
   ```
3. Edit `.env`: set `DB_PASSWORD` and use the same password in `DATABASE_URL`.
   `POSTGRES_PORT` defaults to `5432`; if that port is already in use, choose an
   available local port and use it in both `POSTGRES_PORT` and `DATABASE_URL`.
4. Start infrastructure:
   ```powershell
   docker compose --env-file .env -f infrastructure/docker/docker-compose.yml up -d
   ```
5. Backend terminal:
   ```powershell
   cd backend
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   Copy-Item ..\.env .env
   alembic upgrade head
   uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```
6. Worker terminal:
   ```powershell
   cd C:\AI-Movie-Studio\backend
   .\.venv\Scripts\Activate.ps1
   Copy-Item ..\.env .env -Force
   celery -A app.worker.celery_app.celery_app worker --loglevel=info --pool=solo
   ```
7. Frontend terminal:
   ```powershell
   cd C:\AI-Movie-Studio\frontend
   npm install
   npm run dev
   ```
8. Open http://127.0.0.1:5173. API docs: http://127.0.0.1:8000/docs

If PowerShell blocks venv activation:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

## Tests
With backend running and dependencies installed:
```powershell
cd backend
pytest -q
```

## Implemented endpoints
- `GET /api/v1/health`
- `GET, POST /api/v1/projects`
- `GET, PATCH, DELETE /api/v1/projects/{id}`
- `POST /api/v1/books/upload` (multipart: `project_id`, `file`)
- `GET /api/v1/books/{id}`
- `POST /api/v1/tasks/demo?project_id={uuid}`
- `GET /api/v1/tasks`, `GET /api/v1/tasks/{id}`
- `GET /api/v1/approvals`, `POST /api/v1/approvals`
- `POST /api/v1/approvals/{id}/approve|reject|revision`
- `WS /ws/projects/{project_id}/activity`

## Current limitations
This is a runnable foundation, not the complete movie maker. Uploads are stored,
but book text extraction, authentication, Redis WebSocket broadcasting, cloud
video provider integrations, scene generation, and movie editing are later work.
The WebSocket currently confirms connection only. Do not expose this dev server
to the public internet. Never commit `.env` or provider credentials.
