# Models imported in FK-dependency order so Base.metadata is fully populated
from app.models.user import User  # noqa: F401
from app.models.workspace import Workspace  # noqa: F401
from app.models.session import Session  # noqa: F401
from app.models.video import Video  # noqa: F401
from app.models.processing_job import ProcessingJob  # noqa: F401
from app.models.conversation import Conversation  # noqa: F401
from app.models.message import Message  # noqa: F401
from app.models.frame import Frame  # noqa: F401
from app.models.observation import Observation  # noqa: F401
from app.models.clip import Clip  # noqa: F401
from app.models.event import Event  # noqa: F401
from app.models.entity import Entity  # noqa: F401
from app.models.entity_observation import EntityObservation  # noqa: F401
from app.models.relationship import Relationship  # noqa: F401
from app.models.evidence import Evidence  # noqa: F401
# AI memory models (Experiments 08-12) — imported after all tables they FK into
from app.models.ai_memory import (  # noqa: F401
    AIFrameCaption,
    AISegmentDescription,
    AIVideoSummary,
    AISegmentEmbedding,
    AIChangePoint,
    AIQALog,
    AIProcessingState,
)
from app.database import Base  # noqa: F401

__all__ = [
    "User",
    "Workspace",
    "Session",
    "Video",
    "ProcessingJob",
    "Conversation",
    "Message",
    "Frame",
    "Observation",
    "Clip",
    "Event",
    "Entity",
    "EntityObservation",
    "Relationship",
    "Evidence",
    "AIFrameCaption",
    "AISegmentDescription",
    "AIVideoSummary",
    "AISegmentEmbedding",
    "AIChangePoint",
    "AIQALog",
    "AIProcessingState",
    "Base",
]
