from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session as DBSession

from app.database import get_db
from app.schemas.memory import (
    ClipCreate,
    ClipResponse,
    EntityCreate,
    EntityObservationCreate,
    EntityObservationResponse,
    EntityResponse,
    EventCreate,
    EventResponse,
    EvidenceCreate,
    EvidenceResponse,
    FrameCreate,
    FrameResponse,
    ObservationCreate,
    ObservationResponse,
    RelationshipCreate,
    RelationshipResponse,
)
from app.services import memory_service

router = APIRouter(tags=["memory"])

# ── Frames ────────────────────────────────────────────────────────────────────


@router.get("/api/memory/frames", response_model=list[FrameResponse])
def list_frames(video_id: int, db: DBSession = Depends(get_db)):
    return memory_service.list_frames(db, video_id)


@router.get("/api/memory/frames/{id}", response_model=FrameResponse)
def get_frame(id: int, db: DBSession = Depends(get_db)):
    item = memory_service.get_frame(db, id)
    if item is None:
        raise HTTPException(status_code=404, detail="Frame not found")
    return item


@router.post(
    "/api/memory/frames", response_model=FrameResponse, status_code=status.HTTP_201_CREATED
)
def create_frame(payload: FrameCreate, db: DBSession = Depends(get_db)):
    return memory_service.create_frame(db, payload)


@router.patch("/api/memory/frames/{id}", response_model=FrameResponse)
def update_frame(id: int, payload: dict, db: DBSession = Depends(get_db)):
    item = memory_service.update_frame(db, id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Frame not found")
    return item


@router.delete("/api/memory/frames/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_frame(id: int, db: DBSession = Depends(get_db)):
    if not memory_service.delete_frame(db, id):
        raise HTTPException(status_code=404, detail="Frame not found")


# ── Observations ──────────────────────────────────────────────────────────────


@router.get("/api/memory/observations", response_model=list[ObservationResponse])
def list_observations(video_id: int, db: DBSession = Depends(get_db)):
    return memory_service.list_observations(db, video_id)


@router.get("/api/memory/observations/{id}", response_model=ObservationResponse)
def get_observation(id: int, db: DBSession = Depends(get_db)):
    item = memory_service.get_observation(db, id)
    if item is None:
        raise HTTPException(status_code=404, detail="Observation not found")
    return item


@router.post(
    "/api/memory/observations",
    response_model=ObservationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_observation(payload: ObservationCreate, db: DBSession = Depends(get_db)):
    return memory_service.create_observation(db, payload)


@router.patch("/api/memory/observations/{id}", response_model=ObservationResponse)
def update_observation(id: int, payload: dict, db: DBSession = Depends(get_db)):
    item = memory_service.update_observation(db, id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Observation not found")
    return item


@router.delete("/api/memory/observations/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_observation(id: int, db: DBSession = Depends(get_db)):
    if not memory_service.delete_observation(db, id):
        raise HTTPException(status_code=404, detail="Observation not found")


# ── Clips ─────────────────────────────────────────────────────────────────────


@router.get("/api/memory/clips", response_model=list[ClipResponse])
def list_clips(video_id: int, db: DBSession = Depends(get_db)):
    return memory_service.list_clips(db, video_id)


@router.get("/api/memory/clips/{id}", response_model=ClipResponse)
def get_clip(id: int, db: DBSession = Depends(get_db)):
    item = memory_service.get_clip(db, id)
    if item is None:
        raise HTTPException(status_code=404, detail="Clip not found")
    return item


@router.post(
    "/api/memory/clips", response_model=ClipResponse, status_code=status.HTTP_201_CREATED
)
def create_clip(payload: ClipCreate, db: DBSession = Depends(get_db)):
    return memory_service.create_clip(db, payload)


@router.patch("/api/memory/clips/{id}", response_model=ClipResponse)
def update_clip(id: int, payload: dict, db: DBSession = Depends(get_db)):
    item = memory_service.update_clip(db, id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Clip not found")
    return item


@router.delete("/api/memory/clips/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_clip(id: int, db: DBSession = Depends(get_db)):
    if not memory_service.delete_clip(db, id):
        raise HTTPException(status_code=404, detail="Clip not found")


# ── Events ────────────────────────────────────────────────────────────────────


@router.get("/api/memory/events", response_model=list[EventResponse])
def list_events(video_id: int, db: DBSession = Depends(get_db)):
    return memory_service.list_events(db, video_id)


@router.get("/api/memory/events/{id}", response_model=EventResponse)
def get_event(id: int, db: DBSession = Depends(get_db)):
    item = memory_service.get_event(db, id)
    if item is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return item


@router.post(
    "/api/memory/events", response_model=EventResponse, status_code=status.HTTP_201_CREATED
)
def create_event(payload: EventCreate, db: DBSession = Depends(get_db)):
    return memory_service.create_event(db, payload)


@router.patch("/api/memory/events/{id}", response_model=EventResponse)
def update_event(id: int, payload: dict, db: DBSession = Depends(get_db)):
    item = memory_service.update_event(db, id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return item


@router.delete("/api/memory/events/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(id: int, db: DBSession = Depends(get_db)):
    if not memory_service.delete_event(db, id):
        raise HTTPException(status_code=404, detail="Event not found")


# ── Entities ──────────────────────────────────────────────────────────────────


@router.get("/api/memory/entities", response_model=list[EntityResponse])
def list_entities(video_id: int, db: DBSession = Depends(get_db)):
    return memory_service.list_entities(db, video_id)


@router.get("/api/memory/entities/{id}", response_model=EntityResponse)
def get_entity(id: int, db: DBSession = Depends(get_db)):
    item = memory_service.get_entity(db, id)
    if item is None:
        raise HTTPException(status_code=404, detail="Entity not found")
    return item


@router.post(
    "/api/memory/entities",
    response_model=EntityResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_entity(payload: EntityCreate, db: DBSession = Depends(get_db)):
    return memory_service.create_entity(db, payload)


@router.patch("/api/memory/entities/{id}", response_model=EntityResponse)
def update_entity(id: int, payload: dict, db: DBSession = Depends(get_db)):
    item = memory_service.update_entity(db, id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Entity not found")
    return item


@router.delete("/api/memory/entities/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entity(id: int, db: DBSession = Depends(get_db)):
    if not memory_service.delete_entity(db, id):
        raise HTTPException(status_code=404, detail="Entity not found")


# ── EntityObservations ────────────────────────────────────────────────────────


@router.get(
    "/api/memory/entity-observations", response_model=list[EntityObservationResponse]
)
def list_entity_observations(video_id: int, db: DBSession = Depends(get_db)):
    return memory_service.list_entity_observations(db, video_id)


@router.get(
    "/api/memory/entity-observations/{id}", response_model=EntityObservationResponse
)
def get_entity_observation(id: int, db: DBSession = Depends(get_db)):
    item = memory_service.get_entity_observation(db, id)
    if item is None:
        raise HTTPException(status_code=404, detail="EntityObservation not found")
    return item


@router.post(
    "/api/memory/entity-observations",
    response_model=EntityObservationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_entity_observation(
    payload: EntityObservationCreate, db: DBSession = Depends(get_db)
):
    return memory_service.create_entity_observation(db, payload)


@router.patch(
    "/api/memory/entity-observations/{id}", response_model=EntityObservationResponse
)
def update_entity_observation(id: int, payload: dict, db: DBSession = Depends(get_db)):
    item = memory_service.update_entity_observation(db, id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="EntityObservation not found")
    return item


@router.delete(
    "/api/memory/entity-observations/{id}", status_code=status.HTTP_204_NO_CONTENT
)
def delete_entity_observation(id: int, db: DBSession = Depends(get_db)):
    if not memory_service.delete_entity_observation(db, id):
        raise HTTPException(status_code=404, detail="EntityObservation not found")


# ── Relationships ─────────────────────────────────────────────────────────────


@router.get("/api/memory/relationships", response_model=list[RelationshipResponse])
def list_relationships(video_id: int, db: DBSession = Depends(get_db)):
    return memory_service.list_relationships(db, video_id)


@router.get("/api/memory/relationships/{id}", response_model=RelationshipResponse)
def get_relationship(id: int, db: DBSession = Depends(get_db)):
    item = memory_service.get_relationship(db, id)
    if item is None:
        raise HTTPException(status_code=404, detail="Relationship not found")
    return item


@router.post(
    "/api/memory/relationships",
    response_model=RelationshipResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_relationship(payload: RelationshipCreate, db: DBSession = Depends(get_db)):
    return memory_service.create_relationship(db, payload)


@router.patch("/api/memory/relationships/{id}", response_model=RelationshipResponse)
def update_relationship(id: int, payload: dict, db: DBSession = Depends(get_db)):
    item = memory_service.update_relationship(db, id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Relationship not found")
    return item


@router.delete("/api/memory/relationships/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_relationship(id: int, db: DBSession = Depends(get_db)):
    if not memory_service.delete_relationship(db, id):
        raise HTTPException(status_code=404, detail="Relationship not found")


# ── Evidence ──────────────────────────────────────────────────────────────────


@router.get("/api/memory/evidence", response_model=list[EvidenceResponse])
def list_evidence(video_id: int, db: DBSession = Depends(get_db)):
    return memory_service.list_evidence(db, video_id)


@router.get("/api/memory/evidence/{id}", response_model=EvidenceResponse)
def get_evidence(id: int, db: DBSession = Depends(get_db)):
    item = memory_service.get_evidence(db, id)
    if item is None:
        raise HTTPException(status_code=404, detail="Evidence not found")
    return item


@router.post(
    "/api/memory/evidence",
    response_model=EvidenceResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_evidence(payload: EvidenceCreate, db: DBSession = Depends(get_db)):
    return memory_service.create_evidence(db, payload)


@router.patch("/api/memory/evidence/{id}", response_model=EvidenceResponse)
def update_evidence(id: int, payload: dict, db: DBSession = Depends(get_db)):
    item = memory_service.update_evidence(db, id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Evidence not found")
    return item


@router.delete("/api/memory/evidence/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_evidence(id: int, db: DBSession = Depends(get_db)):
    if not memory_service.delete_evidence(db, id):
        raise HTTPException(status_code=404, detail="Evidence not found")


# ── AI Memory (actual pipeline output) ───────────────────────────────────────


@router.get("/api/memory/ai-captions")
def list_ai_captions(video_id: int, db: DBSession = Depends(get_db)):
    """Frame captions generated by BLIP (AI pipeline stage C)."""
    from app.models.ai_memory import AIFrameCaption
    rows = (
        db.query(AIFrameCaption)
        .filter(AIFrameCaption.video_id == video_id)
        .order_by(AIFrameCaption.timestamp.asc())
        .all()
    )
    return [
        {
            "id": r.id,
            "timestamp": round(r.timestamp or 0, 2),
            "caption": r.caption or "",
            "model": r.blip_model_id or "BLIP",
            "frame_id": r.frame_id,
        }
        for r in rows
    ]


@router.get("/api/memory/ai-summary")
def get_ai_summary(video_id: int, db: DBSession = Depends(get_db)):
    """Video-level summary generated by Qwen (AI pipeline stage D)."""
    from app.models.ai_memory import AIVideoSummary
    row = (
        db.query(AIVideoSummary)
        .filter(AIVideoSummary.video_id == video_id)
        .first()
    )
    if row is None:
        return {"summary": None, "model": None}
    return {"summary": row.summary, "model": row.model_id}


@router.get("/api/memory/ai-clips")
def list_ai_clips(video_id: int, db: DBSession = Depends(get_db)):
    """Temporal chunks created by EXP09 (AI pipeline stage B)."""
    from app.models.clip import Clip
    rows = (
        db.query(Clip)
        .filter(Clip.video_id == video_id)
        .order_by(Clip.start_time.asc())
        .all()
    )
    return [
        {
            "id": r.id,
            "start_time": round(r.start_time, 2),
            "end_time": round(r.end_time, 2),
            "duration": round(r.end_time - r.start_time, 2),
            "description": getattr(r, "description", None) or "",
        }
        for r in rows
    ]


@router.get("/api/memory/ai-frames")
def list_ai_frames(video_id: int, db: DBSession = Depends(get_db)):
    """Frames extracted by EXP08 visual encoder (AI pipeline stage A)."""
    from app.models.frame import Frame
    rows = (
        db.query(Frame)
        .filter(Frame.video_id == video_id)
        .order_by(Frame.timestamp.asc())
        .all()
    )
    return [
        {
            "id": r.id,
            "timestamp": round(r.timestamp, 2),
            "thumbnail_path": getattr(r, "thumbnail_path", None) or "",
        }
        for r in rows
    ]


@router.get("/api/memory/ai-embeddings")
def list_ai_embeddings(video_id: int, db: DBSession = Depends(get_db)):
    """Semantic embeddings indexed for retrieval (AI pipeline stage E)."""
    from app.models.ai_memory import AISegmentEmbedding
    rows = (
        db.query(AISegmentEmbedding)
        .filter(AISegmentEmbedding.video_id == video_id)
        .order_by(AISegmentEmbedding.start_time.asc())
        .all()
    )
    return [
        {
            "id": r.id,
            "start_time": round(r.start_time or 0, 2),
            "end_time": round(r.end_time or 0, 2),
            "text": r.text_content or "",
            "dim": r.embedding_dim,
            "model": r.model_id or "MiniLM",
        }
        for r in rows
    ]


@router.get("/api/memory/ai-state")
def get_ai_state(video_id: int, db: DBSession = Depends(get_db)):
    """Full AI processing state + counts for the memory explorer."""
    from app.models.ai_memory import (
        AIFrameCaption, AIProcessingState, AISegmentEmbedding, AIVideoSummary
    )
    from app.models.clip import Clip
    from app.models.frame import Frame

    state = (
        db.query(AIProcessingState)
        .filter(AIProcessingState.video_id == video_id)
        .first()
    )
    return {
        "state": {
            "visual_encoded": state.visual_encoded if state else False,
            "temporal_encoded": state.temporal_encoded if state else False,
            "captions_generated": state.captions_generated if state else False,
            "summary_generated": state.summary_generated if state else False,
            "embeddings_indexed": state.embeddings_indexed if state else False,
        },
        "counts": {
            "frames": db.query(Frame).filter(Frame.video_id == video_id).count(),
            "clips": db.query(Clip).filter(Clip.video_id == video_id).count(),
            "captions": db.query(AIFrameCaption).filter(AIFrameCaption.video_id == video_id).count(),
            "embeddings": db.query(AISegmentEmbedding).filter(AISegmentEmbedding.video_id == video_id).count(),
            "summary": db.query(AIVideoSummary).filter(AIVideoSummary.video_id == video_id).count(),
        },
    }
