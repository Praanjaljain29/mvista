from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Frame(Base):
    __tablename__ = "frames"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    video_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("videos.id"), nullable=False
    )
    timestamp: Mapped[float] = mapped_column(Float, nullable=False)
    thumbnail_path: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    source_reference: Mapped[str | None] = mapped_column(String(1024), nullable=True)

    video = relationship("Video", back_populates="frames")
    observations = relationship("Observation", back_populates="frame")
    ai_frame_captions = relationship("AIFrameCaption", back_populates="frame")
