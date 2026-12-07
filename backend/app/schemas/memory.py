from pydantic import BaseModel, ConfigDict


class FrameCreate(BaseModel):
    video_id: int
    timestamp: float
    thumbnail_path: str | None = None
    source_reference: str | None = None


class FrameResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    video_id: int
    timestamp: float
    thumbnail_path: str | None
    source_reference: str | None


class ObservationCreate(BaseModel):
    video_id: int
    frame_id: int | None = None
    timestamp: float | None = None
    description: str | None = None
    source_type: str | None = None
    confidence: float | None = None
    status: str = "pending"


class ObservationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    video_id: int
    frame_id: int | None
    timestamp: float | None
    description: str | None
    source_type: str | None
    confidence: float | None
    status: str


class ClipCreate(BaseModel):
    video_id: int
    start_time: float
    end_time: float
    description: str | None = None


class ClipResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    video_id: int
    start_time: float
    end_time: float
    description: str | None


class EventCreate(BaseModel):
    video_id: int
    clip_id: int | None = None
    start_time: float
    end_time: float
    description: str | None = None
    confidence: float | None = None
    status: str = "pending"


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    video_id: int
    clip_id: int | None
    start_time: float
    end_time: float
    description: str | None
    confidence: float | None
    status: str


class EntityCreate(BaseModel):
    video_id: int
    entity_type: str
    display_name: str
    description: str | None = None
    status: str = "active"


class EntityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    video_id: int
    entity_type: str
    display_name: str
    description: str | None
    status: str


class EntityObservationCreate(BaseModel):
    entity_id: int
    observation_id: int
    relationship_type: str | None = None


class EntityObservationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    entity_id: int
    observation_id: int
    relationship_type: str | None


class RelationshipCreate(BaseModel):
    video_id: int
    source_id: int
    target_id: int
    relationship_type: str
    confidence: float | None = None


class RelationshipResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    video_id: int
    source_id: int
    target_id: int
    relationship_type: str
    confidence: float | None


class EvidenceCreate(BaseModel):
    video_id: int
    source_type: str
    source_id: int | None = None
    timestamp: float | None = None
    file_reference: str | None = None


class EvidenceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    video_id: int
    source_type: str
    source_id: int | None
    timestamp: float | None
    file_reference: str | None
