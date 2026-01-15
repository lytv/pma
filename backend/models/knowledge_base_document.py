"""Knowledge Base Document model for RAG-powered PM assistance."""
from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean, Float, JSON
from sqlalchemy.orm import relationship, Mapped, mapped_column
from backend.database.config import Base


class KnowledgeBaseDocument(Base):
    """KnowledgeBaseDocument model for storing PM best practices.

    Attributes:
        id: Unique identifier for the document
        project_id: ID of the project this document relates to (optional, for project-specific docs)
        created_by_id: ID of the user who created this document
        title: Title of the document
        content: Main content of the document
        category: Category of the document (e.g., 'methodology', 'template', 'case_study')
        is_public: Whether the document is publicly accessible
        is_curated: Whether this is a curated document for RAG
        embedding_vector: Vector embedding for semantic search (stored as JSON array)
        embedding_model: Model used to generate the embedding
        created_at: Timestamp when the document was created
        updated_at: Timestamp when the document was last updated
        metadata: Additional metadata (JSON)
        project: Project this document relates to
        created_by: User who created this document
    """

    __tablename__ = "knowledge_base_documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    project_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("projects.id"), nullable=True)
    created_by_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("users.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    is_public: Mapped[bool] = mapped_column(Boolean, default=False)
    is_curated: Mapped[bool] = mapped_column(Boolean, default=False)
    embedding_vector: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    embedding_model: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Relationships
    project: Mapped[Optional["Project"]] = relationship("Project", back_populates="knowledge_base_documents")
    created_by: Mapped[Optional["User"]] = relationship("User", back_populates="knowledge_base_documents")

    def __repr__(self) -> str:
        return f"<KnowledgeBaseDocument(id={self.id}, title='{self.title}', category='{self.category}')>"
