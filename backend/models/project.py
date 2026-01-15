"""Project model with relationships to users, features, and conversations."""
from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship, Mapped, mapped_column
from backend.database.config import Base


class Project(Base):
    """Project model representing product management projects.

    Attributes:
        id: Unique identifier for the project
        name: Name of the project
        description: Detailed description of the project
        owner_id: ID of the user who owns this project
        status: Current status of the project (planning, active, completed, archived)
        is_public: Whether the project is publicly accessible
        created_at: Timestamp when the project was created
        updated_at: Timestamp when the project was last updated
        owner: User who owns this project
        features: List of features in this project
        conversations: List of conversations related to this project
        metadata: Additional metadata for the project (JSON)
    """

    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    owner_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="planning", nullable=False)
    is_public: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Relationships
    owner: Mapped["User"] = relationship("User", back_populates="projects")
    features: Mapped[List["Feature"]] = relationship("Feature", back_populates="project", cascade="all, delete-orphan")
    conversations: Mapped[List["Conversation"]] = relationship("Conversation", back_populates="project", cascade="all, delete-orphan")
    knowledge_base_documents: Mapped[List["KnowledgeBaseDocument"]] = relationship("KnowledgeBaseDocument", back_populates="project", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Project(id={self.id}, name='{self.name}', status='{self.status}')>"
