from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session as DBSession

from app.config import settings
from app.database import get_db
from app.models.processing_job import ProcessingJob
from app.models.session import Session
from app.models.video import Video
from app.schemas.system import HealthResponse, StatsResponse
from app.services.storage import get_storage_usage

router = APIRouter(tags=["system"])


@router.get("/api/system/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok", version="2.0.0")


@router.get("/api/system/stats", response_model=StatsResponse)
def get_stats(db: DBSession = Depends(get_db)):
    session_count = db.query(Session).count()
    video_count = db.query(Video).count()
    job_count = db.query(ProcessingJob).count()
    storage_bytes = get_storage_usage(settings.data_dir)
    recent_sessions = (
        db.query(Session).order_by(Session.created_at.desc()).limit(5).all()
    )
    return StatsResponse(
        session_count=session_count,
        video_count=video_count,
        job_count=job_count,
        storage_bytes_used=storage_bytes,
        recent_sessions=recent_sessions,
    )
