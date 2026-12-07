"""SQLAlchemy ORM models for AI-generated memory data (Experiments 08-12)."""

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    LargeBinary,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AIFrameCaption(Base):
    """BLIP-generated caption for a keyframe (Experiment 11)."""

    __tablename__ = "ai_frame_captions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    video_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("videos.id"), nullable=False
    )
    frame_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("frames.id"), nullable=True
    )
    timestamp: Mapped[float | None] = mapped_column(Float, nullable=True)
    caption: Mapped[str | None] = mapped_column(Text, nullable=True)
    blip_model_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    video = relationship("Video", back_populates="ai_frame_captions")
    frame = relationship("Frame", back_populates="ai_frame_captions")


class AISegmentDescription(Base):
    """Description for a temporal segment (Experiment 11)."""

    __tablename__ = "ai_segment_descriptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    video_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("videos.id"), nullable=False
    )
    clip_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("clips.id"), nullable=True
    )
    start_time: Mapped[float | None] = mapped_column(Float, nullable=True)
    end_time: Mapped[float | None] = mapped_column(Float, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    # 'blip', 'qwen', etc.
    source: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    video = relationship("Video", back_populates="ai_segment_descriptions")
    clip = relationship("Clip", back_populates="ai_segment_descriptions")


class AIVideoSummary(Base):
    """Qwen-generated video-level summary (Experiment 11). One per video."""

    __tablename__ = "ai_video_summaries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    video_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("videos.id"), nullable=False, unique=True
    )
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    model_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    video = relationship("Video", back_populates="ai_video_summary", uselist=False)


class AISegmentEmbedding(Base):
    """MiniLM 384-dim embedding for a text segment (Experiment 12)."""

    __tablename__ = "ai_segment_embeddings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    video_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("videos.id"), nullable=False
    )
    clip_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("clips.id"), nullable=True
    )
    start_time: Mapped[float | None] = mapped_column(Float, nullable=True)
    end_time: Mapped[float | None] = mapped_column(Float, nullable=True)
    # numpy.ndarray.tobytes() — restore with numpy.frombuffer(embedding, dtype=float32)
    embedding: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    embedding_dim: Mapped[int] = mapped_column(Integer, nullable=False, default=384)
    model_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    # The text that was embedded
    text_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    video = relationship("Video", back_populates="ai_segment_embeddings")
    clip = relationship("Clip", back_populates="ai_segment_embeddings")


class AIChangePoint(Base):
    """Heuristic or ground-truth scene change point (Experiment 10)."""

    __tablename__ = "ai_change_points"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    video_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("videos.id"), nullable=False
    )
    timestamp: Mapped[float] = mapped_column(Float, nullable=False)
    # True = heuristic candidate; False = ground-truth boundary
    is_heuristic: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    # e.g. 'cosine_threshold', 'scene_cut'
    method: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    video = relationship("Video", back_populates="ai_change_points")


class AIQALog(Base):
    """Log of a QA exchange produced by the hybrid retrieval pipeline (Experiment 12)."""

    __tablename__ = "ai_qa_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    conversation_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("conversations.id"), nullable=False
    )
    video_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("videos.id"), nullable=False
    )
    question: Mapped[str] = mapped_column(Text, nullable=False)
    answer: Mapped[str | None] = mapped_column(Text, nullable=True)
    # JSON array of evidence items [{text, timestamp, source_type, score}, ...]
    evidence_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    retrieval_ms: Mapped[float | None] = mapped_column(Float, nullable=True)
    model_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    abstained: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    conversation = relationship("Conversation", back_populates="ai_qa_logs")
    video = relationship("Video", back_populates="ai_qa_logs")


class AIProcessingState(Base):
    """Per-video processing checkpoint for idempotent pipeline execution (Experiment 10)."""

    __tablename__ = "ai_processing_states"
    __table_args__ = (UniqueConstraint("video_id", name="uq_ai_processing_states_video_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    video_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("videos.id"), nullable=False, unique=True
    )
    visual_encoded: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    temporal_encoded: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    captions_generated: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    summary_generated: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    embeddings_indexed: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    video = relationship("Video", back_populates="ai_processing_state", uselist=False)
