"""Vector database module initialization."""
from vector_db.models import (
    Document,
    DocumentAddRequest,
    DocumentAddResponse,
    DocumentBase,
    DocumentCreate,
    DocumentWithScore,
    IndexInitRequest,
    IndexInitResponse,
    IndexStats,
    SearchQuery,
    SearchResult,
)
from vector_db.faiss_manager import FAISSIndexManager

__all__ = [
    "FAISSIndexManager",
    "Document",
    "DocumentBase",
    "DocumentCreate",
    "DocumentWithScore",
    "DocumentAddRequest",
    "DocumentAddResponse",
    "IndexInitRequest",
    "IndexInitResponse",
    "IndexStats",
    "SearchQuery",
    "SearchResult",
]
