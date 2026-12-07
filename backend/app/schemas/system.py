from pydantic import BaseModel, ConfigDict

from app.schemas.session import SessionResponse


class HealthResponse(BaseModel):
    status: str
    version: str


class ProviderInfo(BaseModel):
    name: str
    status: str
    description: str


class ProviderStatusResponse(BaseModel):
    providers: list[ProviderInfo]


class StatsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    session_count: int
    video_count: int
    job_count: int
    storage_bytes_used: int
    recent_sessions: list[SessionResponse]
