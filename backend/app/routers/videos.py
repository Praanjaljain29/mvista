from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session as DBSession
from pathlib import Path

from app.config import settings
from app.database import get_db
from app.models.ai_memory import AIProcessingState
from app.models.video import Video
from app.schemas.ai_status import AIStatusResponse
from app.schemas.video import (
    VideoListResponse,
    VideoResponse,
    VideoUploadResponse,
)
from app.services import video_service

router = APIRouter(tags=["videos"])


@router.post(
    "/api/sessions/{session_id}/videos",
    response_model=VideoUploadResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def upload_video(
    session_id: int,
    file: UploadFile,
    background_tasks: BackgroundTasks,
    db: DBSession = Depends(get_db),
):
    # Determine file size (may be 0 for streaming uploads)
    contents = await file.read()
    size_bytes = len(contents)

    # Reset so save_video_file can read it
    await file.seek(0)

    try:
        video_service.validate_upload(file.filename or "", size_bytes, settings)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    dest, stored_filename = await video_service.save_video_file(file, session_id, settings.data_dir)
    record = video_service.create_video_record(
        db,
        session_id=session_id,
        original_filename=file.filename or stored_filename,
        storage_path=str(dest),
        size_bytes=size_bytes,
    )

    background_tasks.add_task(
        video_service.run_processing_pipeline,
        record.id,
        str(dest),
        settings.data_dir,
        settings,
    )

    return record


@router.get(
    "/api/sessions/{session_id}/videos",
    response_model=VideoListResponse,
)
def list_videos_for_session(session_id: int, db: DBSession = Depends(get_db)):
    videos = (
        db.query(Video)
        .filter(Video.session_id == session_id)
        .order_by(Video.created_at.desc())
        .all()
    )
    return VideoListResponse(items=videos, total=len(videos))


@router.get("/api/videos/{video_id}", response_model=VideoResponse)
def get_video(video_id: int, db: DBSession = Depends(get_db)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    return video


@router.get("/api/videos/{video_id}/stream")
def stream_video(video_id: int, db: DBSession = Depends(get_db)):
    """Stream the video file with proper headers for browser playback and seeking."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    path = Path(video.storage_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Video file not found on disk")
    # Determine media type from extension
    ext = path.suffix.lower()
    media_types = {
        ".mp4": "video/mp4",
        ".mov": "video/quicktime",
        ".mkv": "video/x-matroska",
        ".avi": "video/x-msvideo",
        ".webm": "video/webm",
    }
    media_type = media_types.get(ext, "video/mp4")
    return FileResponse(
        path=str(path),
        media_type=media_type,
        filename=video.original_filename,
    )
def delete_video(video_id: int, db: DBSession = Depends(get_db)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    video_service.delete_video_files(video, settings.data_dir)
    db.delete(video)
    db.commit()


@router.post(
    "/api/videos/{video_id}/ai-process",
    status_code=status.HTTP_202_ACCEPTED,
)
def trigger_ai_pipeline(
    video_id: int,
    background_tasks: BackgroundTasks,
    db: DBSession = Depends(get_db),
):
    """Enqueue the AI processing pipeline for a video.

    Returns immediately with the queued job ID.
    """
    video = db.query(Video).filter(Video.id == video_id).first()
    if video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    job = video_service.enqueue_ai_pipeline(db, video_id, background_tasks, settings)
    return {"job_id": job.id, "status": job.status, "video_id": video_id}


@router.get(
    "/api/videos/{video_id}/ai-status",
    response_model=AIStatusResponse,
)
def get_ai_status(video_id: int, db: DBSession = Depends(get_db)):
    """Return the AI processing state for a video."""
    video = db.query(Video).filter(Video.id == video_id).first()
    if video is None:
        raise HTTPException(status_code=404, detail="Video not found")

    state = (
        db.query(AIProcessingState)
        .filter(AIProcessingState.video_id == video_id)
        .first()
    )
    if state is None:
        # Return a default all-false state rather than 404
        from datetime import datetime

        return AIStatusResponse(
            video_id=video_id,
            visual_encoded=False,
            temporal_encoded=False,
            captions_generated=False,
            summary_generated=False,
            embeddings_indexed=False,
            updated_at=datetime.utcnow(),
        )
    return state
