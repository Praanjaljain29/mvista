from datetime import datetime

from pydantic import BaseModel, ConfigDict


class VideoUploadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    session_id: int
    original_filename: str
    upload_status: str
    created_at: datetime


class VideoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    session_id: int
    original_filename: str
    storage_path: str
    size_bytes: int
    duration: float | None
    width: int | None
    height: int | None
    fps: float | None
    codec: str | None
    has_audio: bool
    container_format: str | None
    upload_status: str
    created_at: datetime


class VideoListResponse(BaseModel):
    items: list[VideoResponse]
    total: int
