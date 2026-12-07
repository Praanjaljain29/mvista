from sqlalchemy import Float, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Clip(Base):
    __tablename__ = "clips"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    video_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("videos.id"), nullable=False
    )
    start_time: Mapped[float] = mapped_column(Float, nullable=False)
    end_time: Mapped[float] = mapped_column(Float, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    video = relationship("Video", back_populates="clips")
    events = relationship("Event", back_populates="clip")
    ai_segment_descriptions = relationship(
        "AISegmentDescription", back_populates="clip"
    )
    ai_segment_embeddings = relationship(
        "AISegmentEmbedding", back_populates="clip"
    )
