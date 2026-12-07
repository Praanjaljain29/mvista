from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class EntityObservation(Base):
    __tablename__ = "entity_observations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    entity_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("entities.id"), nullable=False
    )
    observation_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("observations.id"), nullable=False
    )
    relationship_type: Mapped[str | None] = mapped_column(String(128), nullable=True)

    entity = relationship("Entity", back_populates="entity_observations")
    observation = relationship("Observation", back_populates="entity_observations")
