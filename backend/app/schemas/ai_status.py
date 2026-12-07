"""Pydantic schemas for AI processing state endpoints."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AIStatusResponse(BaseModel):
    """Serialised form of an AIProcessingState row."""

    model_config = ConfigDict(from_attributes=True)

    video_id: int
    visual_encoded: bool
    temporal_encoded: bool
    captions_generated: bool
    summary_generated: bool
    embeddings_indexed: bool
    updated_at: datetime
