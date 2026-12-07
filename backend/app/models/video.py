from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Video(Base):
    __tablename__ = "videos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("sessions.id"), nullable=False
    )
    original_filename: Mapped[str] = mapped_column(String(512), nullable=False)
    storage_path: Mapped[str] = mapped_column(String(1024), nullable=False)
    size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    duration: Mapped[float | None] = mapped_column(Float, nullable=True)
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    fps: Mapped[float | None] = mapped_column(Float, nullable=True)
    codec: Mapped[str | None] = mapped_column(String(128), nullable=True)
    has_audio: Mapped[bool] = mapped_column(Boolean, default=False)
    container_format: Mapped[str | None] = mapped_column(String(64), nullable=True)
    upload_status: Mapped[str] = mapped_column(String(32), default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    session = relationship("Session", back_populates="videos")
    processing_jobs = relationship(
        "ProcessingJob", back_populates="video", cascade="all, delete-orphan"
    )
    frames = relationship("Frame", back_populates="video", cascade="all, delete-orphan")
    observations = relationship(
        "Observation", back_populates="video", cascade="all, delete-orphan"
    )
    clips = relationship("Clip", back_populates="video", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="video", cascade="all, delete-orphan")
    entities = relationship(
        "Entity", back_populates="video", cascade="all, delete-orphan"
    )
    relationships = relationship(
        "Relationship", back_populates="video", cascade="all, delete-orphan"
    )
    evidence = relationship(
        "Evidence", back_populates="video", cascade="all, delete-orphan"
    )
    conversations = relationship(
        "Conversation", back_populates="video", cascade="all, delete-orphan"
    )
    # AI memory relationships (Experiments 08-12)
    ai_frame_captions = relationship(
        "AIFrameCaption", back_populates="video", cascade="all, delete-orphan"
    )
    ai_segment_descriptions = relationship(
        "AISegmentDescription", back_populates="video", cascade="all, delete-orphan"
    )
    ai_video_summary = relationship(
        "AIVideoSummary", back_populates="video", uselist=False, cascade="all, delete-orphan"
    )
    ai_segment_embeddings = relationship(
        "AISegmentEmbedding", back_populates="video", cascade="all, delete-orphan"
    )
    ai_change_points = relationship(
        "AIChangePoint", back_populates="video", cascade="all, delete-orphan"
    )
    ai_qa_logs = relationship(
        "AIQALog", back_populates="video", cascade="all, delete-orphan"
    )
    ai_processing_state = relationship(
        "AIProcessingState", back_populates="video", uselist=False, cascade="all, delete-orphan"
    )
