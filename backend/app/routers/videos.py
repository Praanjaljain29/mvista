from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile, status
from sqlalchemy.orm import Session as DBSession

from app.config import settings
from app.database import get_db
from app.models.video import Video
from app.schemas.video import VideoResponse, VideoUploadResponse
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
        db,
        record.id,
        str(dest),
        settings.data_dir,
        settings,
    )

    return record


@router.get("/api/videos/{video_id}", response_model=VideoResponse)
def get_video(video_id: int, db: DBSession = Depends(get_db)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    return video


@router.delete("/api/videos/{video_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_video(video_id: int, db: DBSession = Depends(get_db)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    video_service.delete_video_files(video, settings.data_dir)
    db.delete(video)
    db.commit()
