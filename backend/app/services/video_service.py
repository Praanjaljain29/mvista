import logging
import shutil
from pathlib import Path

from fastapi import BackgroundTasks, UploadFile
from sqlalchemy.orm import Session

from app.models.video import Video
from app.services import ffmpeg_service, job_service, storage

logger = logging.getLogger(__name__)

_CHUNK_SIZE = 64 * 1024  # 64 KB


def validate_upload(filename: str, size_bytes: int, settings) -> None:
    """Raise ValueError if file extension or size is not acceptable."""
    ext = Path(filename).suffix.lstrip(".").lower()
    allowed = [e.lower() for e in settings.allowed_video_extensions]
    if ext not in allowed:
        raise ValueError(
            f"File extension '.{ext}' is not allowed. "
            f"Allowed: {', '.join(allowed)}"
        )
    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    if size_bytes > max_bytes:
        raise ValueError(
            f"File size {size_bytes} bytes exceeds maximum "
            f"{settings.max_upload_size_mb} MB"
        )


async def save_video_file(
    upload_file: UploadFile, session_id: int, data_dir: str
) -> tuple[Path, str]:
    """Stream-write the uploaded file. Returns (full_path, stored_filename)."""
    filename = storage.safe_filename(upload_file.filename or "video.mp4")
    dest = storage.video_storage_path(data_dir, session_id, filename)
    dest.parent.mkdir(parents=True, exist_ok=True)

    with dest.open("wb") as fh:
        while True:
            chunk = await upload_file.read(_CHUNK_SIZE)
            if not chunk:
                break
            fh.write(chunk)

    return dest, filename


def create_video_record(
    db: Session,
    session_id: int,
    original_filename: str,
    storage_path: str,
    size_bytes: int,
) -> Video:
    video = Video(
        session_id=session_id,
        original_filename=original_filename,
        storage_path=storage_path,
        size_bytes=size_bytes,
        upload_status="pending",
    )
    db.add(video)
    db.commit()
    db.refresh(video)
    return video


def run_processing_pipeline(
    db: Session,
    video_id: int,
    video_path: str,
    data_dir: str,
    settings,
) -> None:
    """
    Background task: metadata extraction → thumbnail generation → preview generation.
    Sets video.upload_status = 'ready' on full success, 'failed' on any error.
    """
    video = db.query(Video).filter(Video.id == video_id).first()
    if video is None:
        logger.error("run_processing_pipeline: video %d not found", video_id)
        return

    meta_job = job_service.create_job(db, video_id, "metadata_extraction")
    thumb_job = job_service.create_job(db, video_id, "thumbnail_generation")
    preview_job = job_service.create_job(db, video_id, "preview_generation")

    current_job_id = meta_job.id

    try:
        # ── 1. Metadata extraction ──────────────────────────────────────────
        job_service.start_job(db, meta_job.id)
        current_job_id = meta_job.id
        meta = ffmpeg_service.extract_metadata(video_path, settings.ffprobe_path)
        video.duration = meta.get("duration")
        video.width = meta.get("width")
        video.height = meta.get("height")
        video.fps = meta.get("fps")
        video.codec = meta.get("codec")
        video.has_audio = meta.get("has_audio", False)
        video.container_format = meta.get("container_format")
        db.commit()
        job_service.complete_job(db, meta_job.id)

        # ── 2. Thumbnail generation ─────────────────────────────────────────
        job_service.start_job(db, thumb_job.id)
        current_job_id = thumb_job.id
        duration = video.duration or 0.0
        ffmpeg_service.generate_thumbnails(
            video_path, video_id, data_dir, duration, settings.ffmpeg_path
        )
        job_service.complete_job(db, thumb_job.id)

        # ── 3. Preview generation ───────────────────────────────────────────
        job_service.start_job(db, preview_job.id)
        current_job_id = preview_job.id
        ffmpeg_service.generate_preview_strip(
            video_path, video_id, data_dir, duration, settings.ffmpeg_path
        )
        job_service.complete_job(db, preview_job.id)

        # ── Done ────────────────────────────────────────────────────────────
        video.upload_status = "ready"
        db.commit()
        logger.info("Processing pipeline completed for video %d", video_id)

    except Exception as exc:  # pylint: disable=broad-except
        logger.error("Processing pipeline failed for video %d: %s", video_id, exc)
        try:
            job_service.fail_job(db, current_job_id, str(exc))
        except Exception:  # pylint: disable=broad-except
            pass
        try:
            video.upload_status = "failed"
            db.commit()
        except Exception:  # pylint: disable=broad-except
            pass


def delete_video_files(video: Video, data_dir: str) -> None:
    """Remove stored video file and generated asset directories."""
    # Video file
    video_path = Path(video.storage_path)
    if video_path.exists():
        video_path.unlink(missing_ok=True)

    # Thumbnail directory
    thumb_dir = storage.thumbnail_dir(data_dir, video.id)
    if thumb_dir.exists():
        shutil.rmtree(thumb_dir, ignore_errors=True)

    # Preview directory
    prev_dir = storage.preview_dir(data_dir, video.id)
    if prev_dir.exists():
        shutil.rmtree(prev_dir, ignore_errors=True)


def enqueue_ai_pipeline(
    db: Session,
    video_id: int,
    background_tasks: BackgroundTasks,
    settings,
):
    """Create an ai_pipeline job and schedule it as a background task.

    Returns the ProcessingJob record (status='queued') immediately.
    The actual ML work runs in the background with its own DB session.
    """
    from app.services.ai_pipeline import run_ai_pipeline_isolated

    pipeline_job = job_service.create_job(db, video_id, "ai_pipeline")
    background_tasks.add_task(run_ai_pipeline_isolated, video_id, settings)
    return pipeline_job
