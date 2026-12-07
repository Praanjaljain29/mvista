from sqlalchemy.orm import Session

from app.models.clip import Clip
from app.models.entity import Entity
from app.models.entity_observation import EntityObservation
from app.models.event import Event
from app.models.evidence import Evidence
from app.models.frame import Frame
from app.models.observation import Observation
from app.models.relationship import Relationship
from app.schemas.memory import (
    ClipCreate,
    EntityCreate,
    EntityObservationCreate,
    EventCreate,
    EvidenceCreate,
    FrameCreate,
    ObservationCreate,
    RelationshipCreate,
)

# ── Frames ────────────────────────────────────────────────────────────────────


def create_frame(db: Session, data: FrameCreate) -> Frame:
    frame = Frame(**data.model_dump())
    db.add(frame)
    db.commit()
    db.refresh(frame)
    return frame


def get_frame(db: Session, id: int) -> Frame | None:
    return db.query(Frame).filter(Frame.id == id).first()


def list_frames(db: Session, video_id: int, skip: int = 0, limit: int = 50) -> list[Frame]:
    return (
        db.query(Frame)
        .filter(Frame.video_id == video_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_frame(db: Session, id: int, data: dict) -> Frame | None:
    frame = db.query(Frame).filter(Frame.id == id).first()
    if frame is None:
        return None
    for k, v in data.items():
        setattr(frame, k, v)
    db.commit()
    db.refresh(frame)
    return frame


def delete_frame(db: Session, id: int) -> bool:
    frame = db.query(Frame).filter(Frame.id == id).first()
    if frame is None:
        return False
    db.delete(frame)
    db.commit()
    return True


# ── Observations ──────────────────────────────────────────────────────────────


def create_observation(db: Session, data: ObservationCreate) -> Observation:
    obs = Observation(**data.model_dump())
    db.add(obs)
    db.commit()
    db.refresh(obs)
    return obs


def get_observation(db: Session, id: int) -> Observation | None:
    return db.query(Observation).filter(Observation.id == id).first()


def list_observations(
    db: Session, video_id: int, skip: int = 0, limit: int = 50
) -> list[Observation]:
    return (
        db.query(Observation)
        .filter(Observation.video_id == video_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_observation(db: Session, id: int, data: dict) -> Observation | None:
    obs = db.query(Observation).filter(Observation.id == id).first()
    if obs is None:
        return None
    for k, v in data.items():
        setattr(obs, k, v)
    db.commit()
    db.refresh(obs)
    return obs


def delete_observation(db: Session, id: int) -> bool:
    obs = db.query(Observation).filter(Observation.id == id).first()
    if obs is None:
        return False
    db.delete(obs)
    db.commit()
    return True


# ── Clips ─────────────────────────────────────────────────────────────────────


def create_clip(db: Session, data: ClipCreate) -> Clip:
    clip = Clip(**data.model_dump())
    db.add(clip)
    db.commit()
    db.refresh(clip)
    return clip


def get_clip(db: Session, id: int) -> Clip | None:
    return db.query(Clip).filter(Clip.id == id).first()


def list_clips(db: Session, video_id: int, skip: int = 0, limit: int = 50) -> list[Clip]:
    return (
        db.query(Clip)
        .filter(Clip.video_id == video_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_clip(db: Session, id: int, data: dict) -> Clip | None:
    clip = db.query(Clip).filter(Clip.id == id).first()
    if clip is None:
        return None
    for k, v in data.items():
        setattr(clip, k, v)
    db.commit()
    db.refresh(clip)
    return clip


def delete_clip(db: Session, id: int) -> bool:
    clip = db.query(Clip).filter(Clip.id == id).first()
    if clip is None:
        return False
    db.delete(clip)
    db.commit()
    return True


# ── Events ────────────────────────────────────────────────────────────────────


def create_event(db: Session, data: EventCreate) -> Event:
    event = Event(**data.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def get_event(db: Session, id: int) -> Event | None:
    return db.query(Event).filter(Event.id == id).first()


def list_events(db: Session, video_id: int, skip: int = 0, limit: int = 50) -> list[Event]:
    return (
        db.query(Event)
        .filter(Event.video_id == video_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_event(db: Session, id: int, data: dict) -> Event | None:
    event = db.query(Event).filter(Event.id == id).first()
    if event is None:
        return None
    for k, v in data.items():
        setattr(event, k, v)
    db.commit()
    db.refresh(event)
    return event


def delete_event(db: Session, id: int) -> bool:
    event = db.query(Event).filter(Event.id == id).first()
    if event is None:
        return False
    db.delete(event)
    db.commit()
    return True


# ── Entities ──────────────────────────────────────────────────────────────────


def create_entity(db: Session, data: EntityCreate) -> Entity:
    entity = Entity(**data.model_dump())
    db.add(entity)
    db.commit()
    db.refresh(entity)
    return entity


def get_entity(db: Session, id: int) -> Entity | None:
    return db.query(Entity).filter(Entity.id == id).first()


def list_entities(
    db: Session, video_id: int, skip: int = 0, limit: int = 50
) -> list[Entity]:
    return (
        db.query(Entity)
        .filter(Entity.video_id == video_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_entity(db: Session, id: int, data: dict) -> Entity | None:
    entity = db.query(Entity).filter(Entity.id == id).first()
    if entity is None:
        return None
    for k, v in data.items():
        setattr(entity, k, v)
    db.commit()
    db.refresh(entity)
    return entity


def delete_entity(db: Session, id: int) -> bool:
    entity = db.query(Entity).filter(Entity.id == id).first()
    if entity is None:
        return False
    db.delete(entity)
    db.commit()
    return True


# ── EntityObservations ────────────────────────────────────────────────────────


def create_entity_observation(
    db: Session, data: EntityObservationCreate
) -> EntityObservation:
    eo = EntityObservation(**data.model_dump())
    db.add(eo)
    db.commit()
    db.refresh(eo)
    return eo


def get_entity_observation(db: Session, id: int) -> EntityObservation | None:
    return db.query(EntityObservation).filter(EntityObservation.id == id).first()


def list_entity_observations(
    db: Session, video_id: int, skip: int = 0, limit: int = 50
) -> list[EntityObservation]:
    # Join through entity to filter by video_id
    return (
        db.query(EntityObservation)
        .join(Entity, EntityObservation.entity_id == Entity.id)
        .filter(Entity.video_id == video_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_entity_observation(
    db: Session, id: int, data: dict
) -> EntityObservation | None:
    eo = db.query(EntityObservation).filter(EntityObservation.id == id).first()
    if eo is None:
        return None
    for k, v in data.items():
        setattr(eo, k, v)
    db.commit()
    db.refresh(eo)
    return eo


def delete_entity_observation(db: Session, id: int) -> bool:
    eo = db.query(EntityObservation).filter(EntityObservation.id == id).first()
    if eo is None:
        return False
    db.delete(eo)
    db.commit()
    return True


# ── Relationships ─────────────────────────────────────────────────────────────


def create_relationship(db: Session, data: RelationshipCreate) -> Relationship:
    rel = Relationship(**data.model_dump())
    db.add(rel)
    db.commit()
    db.refresh(rel)
    return rel


def get_relationship(db: Session, id: int) -> Relationship | None:
    return db.query(Relationship).filter(Relationship.id == id).first()


def list_relationships(
    db: Session, video_id: int, skip: int = 0, limit: int = 50
) -> list[Relationship]:
    return (
        db.query(Relationship)
        .filter(Relationship.video_id == video_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_relationship(db: Session, id: int, data: dict) -> Relationship | None:
    rel = db.query(Relationship).filter(Relationship.id == id).first()
    if rel is None:
        return None
    for k, v in data.items():
        setattr(rel, k, v)
    db.commit()
    db.refresh(rel)
    return rel


def delete_relationship(db: Session, id: int) -> bool:
    rel = db.query(Relationship).filter(Relationship.id == id).first()
    if rel is None:
        return False
    db.delete(rel)
    db.commit()
    return True


# ── Evidence ──────────────────────────────────────────────────────────────────


def create_evidence(db: Session, data: EvidenceCreate) -> Evidence:
    ev = Evidence(**data.model_dump())
    db.add(ev)
    db.commit()
    db.refresh(ev)
    return ev


def get_evidence(db: Session, id: int) -> Evidence | None:
    return db.query(Evidence).filter(Evidence.id == id).first()


def list_evidence(
    db: Session, video_id: int, skip: int = 0, limit: int = 50
) -> list[Evidence]:
    return (
        db.query(Evidence)
        .filter(Evidence.video_id == video_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_evidence(db: Session, id: int, data: dict) -> Evidence | None:
    ev = db.query(Evidence).filter(Evidence.id == id).first()
    if ev is None:
        return None
    for k, v in data.items():
        setattr(ev, k, v)
    db.commit()
    db.refresh(ev)
    return ev


def delete_evidence(db: Session, id: int) -> bool:
    ev = db.query(Evidence).filter(Evidence.id == id).first()
    if ev is None:
        return False
    db.delete(ev)
    db.commit()
    return True
