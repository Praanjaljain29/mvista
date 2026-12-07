from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ConversationCreate(BaseModel):
    title: str | None = None


class ConversationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    session_id: int
    title: str | None
    created_at: datetime
    updated_at: datetime


class MessageCreate(BaseModel):
    role: str
    content: str
    video_id: int | None = None


class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    conversation_id: int
    role: str
    content: str
    created_at: datetime


class ConversationListResponse(BaseModel):
    items: list[ConversationResponse]
    total: int


class MessageListResponse(BaseModel):
    items: list[MessageResponse]
    total: int


class QAEvidenceItem(BaseModel):
    source_type: str
    timestamp: float | None = None
    text_content: str
    score: float


class QAMessageResponse(MessageResponse):
    evidence: list[QAEvidenceItem] | None = None
    abstained: bool | None = None
