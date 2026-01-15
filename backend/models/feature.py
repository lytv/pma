"""Feature model for tracking product features and prioritization."""
from datetime import datetime
from typing import List, Optional
from enum import Enum
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Float, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship, Mapped, mapped_column
from backend.database.config import Base


class FeatureStatus(str, Enum):
    """Enumeration of feature statuses."""
    IDEA = "idea"
    BACKLOG = "backlog"
    PRIORITIZED = "prioritized"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    COMPLETED = "completed"
    DEPRECATED = "deprecated"


class FeaturePriority(str, Enum):
    """Enumeration of priority levels using MoSCoW method."""
    MUST_HAVE = "must_have"
    SHOULD_HAVE = "should_have"
    COULD_HAVE = "could_have"
    WONT_HAVE = "wont_have"


class Feature(Base):
    """Feature model representing product features.

    Attributes:
        id: Unique identifier for the feature
        project_id: ID of the project this feature belongs to
        name: Name of the feature
        description: Detailed description of the feature
        status: Current status of the feature
        priority: Priority level (MoSCoW)
        rice_score: RICE prioritization score (Reach, Impact, Confidence, Effort)
        created_at: Timestamp when the feature was created
        updated_at: Timestamp when the feature was last updated
        acceptance_criteria: JSON array of acceptance criteria
        user_stories: JSON array of user stories
        metadata: Additional metadata (JSON)
        project: Project this feature belongs to
    """

    __tablename__ = "features"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    project_id: Mapped[int] = mapped_column(Integer, ForeignKey("projects.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="backlog", nullable=False)
    priority: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    rice_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    acceptance_criteria: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    user_stories: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="features")

    def __repr__(self) -> str:
        return f"<Feature(id={self.id}, name='{self.name}', status='{self.status}')>"
