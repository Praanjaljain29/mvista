"""
Research router — import historical EXP10/11/12 memory archives.

Endpoints:
  POST /api/research/import            — upload a zip and start an import
  GET  /api/research/import/status/{job_id}
  GET  /api/research/workspaces        — list research-workspace sessions
"""

from __future__ import annotations

import shutil
import tempfile
import uuid
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session as DBSession

from app.database import get_db
from app.schemas.research import ImportRequest, ImportReport, ImportStatusResponse
from app.services.research_importer import ResearchMemoryImporter

router = APIRouter(tags=["research"])

# In-memory import job registry (a background-task-safe job store).
_import_jobs: dict[str, dict] = {}

_VALID_ARCHIVE_TYPES = {"exp10", "exp11", "exp12"}


def _run_import(archive_path: str, archive_type: str, job_id: str) -> None:
    """Background task: open a fresh session and run the import."""
    from app.database import SessionLocal

    job = _import_jobs.get(job_id)
    if job is not None:
        job["status"] = "running"

    db = SessionLocal()
    try:
        importer = ResearchMemoryImporter()
        report = importer.import_from_archive(archive_path, archive_type, db)
        _import_jobs[job_id] = {
            "status": "completed",
            "report": ImportReport(
                imported=report.imported,
                skipped=report.skipped,
                failed=report.failed,
                errors=report.errors,
            ),
        }
    except Exception as exc:
        _import_jobs[job_id] = {
            "status": "failed",
            "report": ImportReport(
                errors=[str(exc)],
            ),
        }
    finally:
        db.close()
        # Clean up the temp copy of the uploaded archive
        try:
            Path(archive_path).unlink(missing_ok=True)
        except Exception:
            pass


@router.post("/api/research/import", status_code=202)
async def start_import(
    background_tasks: BackgroundTasks,
    file: UploadFile | None = File(None),
    archive_type: str = Form(...),
    workspace_name: str = Form("Research Import"),
    db: DBSession = Depends(get_db),
):
    """Start an import job. Accepts either a zip upload or a server-side path."""
    if archive_type not in _VALID_ARCHIVE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"archive_type must be one of {sorted(_VALID_ARCHIVE_TYPES)}",
        )

    archive_path: str | None = None

    if file is not None and file.filename:
        # Save the uploaded zip to a temp path (handles spaces in names safely)
        suffix = Path(file.filename).suffix or ".zip"
        tmp = tempfile.NamedTemporaryFile(
            delete=False, suffix=suffix, prefix="vista_import_"
        )
        try:
            shutil.copyfileobj(file.file, tmp)
            tmp.close()
            archive_path = tmp.name
        except Exception:
            tmp.close()
            Path(tmp.name).unlink(missing_ok=True)
            raise HTTPException(status_code=500, detail="Failed to store upload")

    if archive_path is None:
        raise HTTPException(
            status_code=400,
            detail="Either a zip file upload or archive_path is required",
        )

    job_id = str(uuid.uuid4())
    _import_jobs[job_id] = {"status": "queued", "report": None}

    background_tasks.add_task(_run_import, archive_path, archive_type, job_id)

    return {"job_id": job_id, "status": "queued"}


@router.post("/api/research/import/from-path", status_code=202)
def start_import_from_path(
    payload: ImportRequest,
    background_tasks: BackgroundTasks,
    db: DBSession = Depends(get_db),
):
    """Start an import from a server-side archive path (no upload)."""
    if payload.archive_type not in _VALID_ARCHIVE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"archive_type must be one of {sorted(_VALID_ARCHIVE_TYPES)}",
        )
    if not payload.archive_path:
        raise HTTPException(status_code=400, detail="archive_path is required")

    job_id = str(uuid.uuid4())
    _import_jobs[job_id] = {"status": "queued", "report": None}

    background_tasks.add_task(
        _run_import, payload.archive_path, payload.archive_type, job_id
    )

    return {"job_id": job_id, "status": "queued"}


@router.get(
    "/api/research/import/status/{job_id}",
    response_model=ImportStatusResponse,
)
def get_import_status(job_id: str):
    job = _import_jobs.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Unknown import job")
    return ImportStatusResponse(
        job_id=job_id,
        status=job["status"],
        report=job.get("report"),
    )


@router.get("/api/research/workspaces")
def list_research_workspaces(db: DBSession = Depends(get_db)):
    """List sessions that belong to the research workspace."""
    from app.models.session import Session as AppSession

    sessions = (
        db.query(AppSession)
        .filter(AppSession.title.ilike("research%"))
        .all()
    )
    return {
        "items": [
            {
                "id": s.id,
                "title": s.title,
                "description": s.description,
                "created_at": s.created_at.isoformat(),
            }
            for s in sessions
        ],
        "total": len(sessions),
    }
