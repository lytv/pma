"""Pydantic models for vector database operations."""
from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class DocumentBase(BaseModel):
    """Base document model with common fields."""
    content: str = Field(..., description="Document content to be indexed")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Document metadata")


class DocumentCreate(DocumentBase):
    """Model for creating a new document."""
    pass


class Document(DocumentBase):
    """Document model with ID and timestamps."""
    id: str = Field(..., description="Unique document identifier")
    embedding_id: int = Field(..., description="ID of the embedding in FAISS index")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True


class DocumentWithScore(Document):
    """Document with similarity score from search."""
    score: float = Field(..., description="Similarity score (0-1, higher is better)")


class SearchQuery(BaseModel):
    """Model for similarity search query."""
    query: str = Field(..., description="Search query text")
    k: int = Field(default=5, ge=1, le=100, description="Number of results to return")
    filter_metadata: dict[str, Any] = Field(default_factory=dict, description="Metadata filters")


class SearchResult(BaseModel):
    """Model for search results."""
    query: str
    documents: list[DocumentWithScore]
    total_results: int
    search_time_ms: float


class IndexStats(BaseModel):
    """Model for FAISS index statistics."""
    total_documents: int = Field(..., description="Total number of documents in index")
    dimension: int = Field(..., description="Embedding dimension")
    index_type: str = Field(..., description="Type of FAISS index")
    is_empty: bool = Field(..., description="Whether the index is empty")
    last_updated: datetime | None = Field(None, description="Last update timestamp")


class DocumentAddRequest(BaseModel):
    """Request model for adding documents."""
    documents: list[DocumentCreate] = Field(..., description="Documents to add")
    batch_size: int = Field(default=100, ge=1, le=1000, description="Batch size for processing")


class DocumentAddResponse(BaseModel):
    """Response model for adding documents."""
    added_count: int = Field(..., description="Number of documents added")
    document_ids: list[str] = Field(..., description="IDs of added documents")
    processing_time_ms: float = Field(..., description="Processing time in milliseconds")


class IndexInitRequest(BaseModel):
    """Request model for initializing index."""
    dimension: int = Field(default=1536, ge=1, le=4096, description="Embedding dimension")
    index_type: str = Field(default="Flat", description="FAISS index type (Flat, IVF, HNSW)")


class IndexInitResponse(BaseModel):
    """Response model for index initialization."""
    success: bool
    message: str
    stats: IndexStats


# Document Ingestion Models

class ChunkingStrategyEnum(str, Enum):
    """Document chunking strategies."""
    PARAGRAPH = "paragraph"
    SENTENCE = "sentence"
    RECURSIVE = "recursive"
    MARKDOWN = "markdown"
    TOKEN_BASED = "token_based"


class DocumentSourceEnum(str, Enum):
    """Source types for documents."""
    TEXT = "text"
    MARKDOWN = "markdown"
    FILE = "file"
    API = "api"


class ChunkingConfigModel(BaseModel):
    """Configuration for document chunking."""
    strategy: ChunkingStrategyEnum = ChunkingStrategyEnum.RECURSIVE
    chunk_size: int = Field(default=1000, ge=100, le=10000)
    chunk_overlap: int = Field(default=200, ge=0, le=5000)
    separators: list[str] | None = Field(default=None)
    keep_separators: bool = False
    is_separator_regex: bool = False
    tokens_per_chunk: int = Field(default=256, ge=50, le=1000)


class SourceDocumentModel(BaseModel):
    """Model for a source document to ingest."""
    title: str = Field(..., min_length=1, max_length=500)
    content: str = Field(..., min_length=1)
    source_type: DocumentSourceEnum = DocumentSourceEnum.TEXT
    metadata: dict[str, Any] = Field(default_factory=dict)

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Product Requirements Document",
                "content": "This is the detailed product requirements document...",
                "source_type": "markdown",
                "metadata": {"author": "John Doe", "version": "1.0"}
            }
        }


class DocumentIngestionRequest(BaseModel):
    """Request model for ingesting a single document."""
    document: SourceDocumentModel
    chunking_config: ChunkingConfigModel | None = None


class BatchDocumentIngestionRequest(BaseModel):
    """Request model for batch document ingestion."""
    documents: list[SourceDocumentModel]
    chunking_config: ChunkingConfigModel | None = None
    parallel: bool = True
    max_concurrent: int = Field(default=5, ge=1, le=20)


class IngestionResultModel(BaseModel):
    """Model for ingestion result."""
    document_id: str
    title: str
    source_type: str
    total_chunks: int
    total_characters: int
    total_tokens: int
    processing_time_ms: float
    chunk_ids: list[str]
    status: str
    error_message: str | None = None

    class Config:
        json_schema_extra = {
            "example": {
                "document_id": "550e8400-e29b-41d4-a716-446655440000",
                "title": "Product Requirements Document",
                "source_type": "markdown",
                "total_chunks": 15,
                "total_characters": 15000,
                "total_tokens": 2500,
                "processing_time_ms": 1250.5,
                "chunk_ids": ["chunk1", "chunk2", ...],
                "status": "success",
                "error_message": None
            }
        }


class BatchIngestionResponse(BaseModel):
    """Response model for batch document ingestion."""
    total_documents: int
    successful: int
    failed: int
    total_chunks: int
    total_processing_time_ms: float
    results: list[IngestionResultModel]


class ChunkEstimateRequest(BaseModel):
    """Request model for estimating chunk count."""
    content: str = Field(..., min_length=1)
    chunking_config: ChunkingConfigModel | None = None
