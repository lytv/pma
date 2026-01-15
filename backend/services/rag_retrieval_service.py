"""RAG Retrieval Service for semantic search with context window management."""
import time
from typing import Any
from loguru import logger

from services.vector_db_service import (
    VectorDatabaseService,
    get_vector_db_service,
)
from vector_db.models import (
    SearchQuery,
    SearchResult,
    DocumentWithScore,
)
from app.core.logging import logger


class RAGRetrievalService:
    """Service for retrieving relevant PM documents with context window management.

    This service provides:
    - Semantic search using vector embeddings
    - Token-aware context window management
    - PM document filtering and categorization
    - Configurable retrieval parameters
    """

    # Default token limits for different LLM models
    DEFAULT_TOKEN_LIMITS = {
        "gpt-4": 8192,
        "gpt-4-turbo": 128000,
        "gpt-3.5-turbo": 16384,
        "claude-2": 100000,
        "claude-3-sonnet": 200000,
        "claude-3-opus": 200000,
    }

    # Default context window settings
    DEFAULT_CONTEXT_SETTINGS = {
        "max_documents": 5,
        "max_tokens": 4000,
        "min_score_threshold": 0.3,
        "model": "gpt-4",
    }

    def __init__(
        self,
        vector_db_service: VectorDatabaseService | None = None,
    ):
        """Initialize the RAG retrieval service.

        Args:
            vector_db_service: Vector database service instance
        """
        self.vector_db_service = vector_db_service or get_vector_db_service()

    async def retrieve_relevant_documents(
        self,
        query: str,
        max_documents: int = 5,
        max_tokens: int = 4000,
        min_score_threshold: float = 0.3,
        filter_metadata: dict[str, Any] | None = None,
        categories: list[str] | None = None,
        project_id: int | None = None,
    ) -> dict[str, Any]:
        """Retrieve relevant PM documents based on user query.

        This method performs semantic search and manages the context window
        to ensure optimal performance for LLM inference.

        Args:
            query: User query for semantic search
            max_documents: Maximum number of documents to retrieve
            max_tokens: Maximum token count for context window
            min_score_threshold: Minimum similarity score threshold (0-1)
            filter_metadata: Additional metadata filters
            categories: Filter by document categories (e.g., ['methodology', 'template'])
            project_id: Filter by project ID

        Returns:
            Dictionary with retrieved documents and metadata
        """
        start_time = time.time()

        # Build search query with filters
        search_filter = filter_metadata or {}

        # Add category filter if specified
        if categories:
            search_filter["category"] = {"$in": categories}

        # Add project filter if specified
        if project_id:
            search_filter["project_id"] = project_id

        # Create search query
        search_query = SearchQuery(
            query=query,
            k=max_documents * 2,  # Fetch more to allow for filtering
            filter_metadata=search_filter,
        )

        # Perform semantic search
        search_result = await self.vector_db_service.search(search_query)

        # Filter and rank results
        filtered_documents = self._filter_and_rank_documents(
            search_result.documents,
            min_score_threshold,
            max_tokens,
        )

        # Apply final document limit
        final_documents = filtered_documents[:max_documents]

        # Calculate token usage
        total_tokens = self._estimate_token_count(final_documents)

        retrieval_time = (time.time() - start_time) * 1000

        return {
            "documents": [doc.model_dump() for doc in final_documents],
            "total_results": len(final_documents),
            "total_tokens": total_tokens,
            "retrieval_time_ms": retrieval_time,
            "query": query,
            "context_window": {
                "max_documents": max_documents,
                "max_tokens": max_tokens,
                "used_documents": len(final_documents),
                "used_tokens": total_tokens,
            },
        }

    def _filter_and_rank_documents(
        self,
        documents: list[DocumentWithScore],
        min_score_threshold: float,
        max_tokens: int,
    ) -> list[DocumentWithScore]:
        """Filter documents by score and rank by relevance.

        Args:
            documents: List of documents with scores
            min_score_threshold: Minimum similarity score
            max_tokens: Maximum token count

        Returns:
            Filtered and ranked documents
        """
        # Filter by minimum score
        filtered = [
            doc for doc in documents
            if doc.score >= min_score_threshold
        ]

        # Sort by score (descending)
        filtered.sort(key=lambda x: x.score, reverse=True)

        # Track token usage and filter if needed
        result = []
        current_tokens = 0

        for doc in filtered:
            doc_tokens = self._estimate_token_count([doc])
            if current_tokens + doc_tokens <= max_tokens:
                result.append(doc)
                current_tokens += doc_tokens

        return result

    def _estimate_token_count(
        self,
        documents: list[DocumentWithScore],
    ) -> int:
        """Estimate token count for documents.

        Uses a simple approximation: ~4 characters per token.

        Args:
            documents: List of documents

        Returns:
            Estimated token count
        """
        total_chars = sum(
            len(doc.content) + len(doc.metadata.get("title", ""))
            for doc in documents
        )
        return max(1, total_chars // 4)

    async def retrieve_pm_documents(
        self,
        query: str,
        document_types: list[str] | None = None,
        max_documents: int = 5,
    ) -> dict[str, Any]:
        """Retrieve PM-specific documents with optimal context window.

        This is a convenience method for retrieving PM documents with
        sensible defaults for product management use cases.

        Args:
            query: User query for semantic search
            document_types: Types of PM documents (methodology, template, etc.)
            max_documents: Maximum number of documents to retrieve

        Returns:
            Dictionary with retrieved documents and context information
        """
        # Default PM document categories
        if document_types is None:
            document_types = [
                "methodology",
                "template",
                "case_study",
                "best_practice",
                "framework",
            ]

        return await self.retrieve_relevant_documents(
            query=query,
            max_documents=max_documents,
            max_tokens=4000,
            min_score_threshold=0.3,
            categories=document_types,
        )

    def format_context_for_llm(
        self,
        documents: list[DocumentWithScore],
        include_metadata: bool = True,
        include_scores: bool = False,
    ) -> str:
        """Format retrieved documents for LLM context.

        Args:
            documents: List of documents to format
            include_metadata: Include document metadata
            include_scores: Include similarity scores

        Returns:
            Formatted context string
        """
        context_parts = ["# Relevant PM Documents\n"]

        for i, doc in enumerate(documents, 1):
            part = f"\n## Document {i}"

            if include_scores:
                part += f" (Score: {doc.score:.2f})"

            part += f"\n### {doc.metadata.get('title', 'Untitled')}\n"
            part += f"{doc.content}\n"

            if include_metadata and doc.metadata:
                meta_parts = []
                for key, value in doc.metadata.items():
                    if key not in ["title", "content", "document_id"]:
                        meta_parts.append(f"- {key}: {value}")

                if meta_parts:
                    part += "\n### Metadata\n" + "\n".join(meta_parts)

            context_parts.append(part)

        return "\n".join(context_parts)

    def calculate_context_window_stats(
        self,
        documents: list[DocumentWithScore],
        model: str = "gpt-4",
    ) -> dict[str, Any]:
        """Calculate context window statistics for a set of documents.

        Args:
            documents: List of documents
            model: LLM model name for context window limits

        Returns:
            Dictionary with context window statistics
        """
        total_tokens = self._estimate_token_count(documents)
        max_tokens = self.DEFAULT_TOKEN_LIMITS.get(
            model,
            self.DEFAULT_TOKEN_LIMITS["gpt-4"],
        )

        return {
            "total_documents": len(documents),
            "total_tokens": total_tokens,
            "max_tokens": max_tokens,
            "utilization_percent": round(
                (total_tokens / max_tokens) * 100, 2
            ),
            "model": model,
            "within_limit": total_tokens <= max_tokens,
        }


# Singleton instance
_rag_service: RAGRetrievalService | None = None


def get_rag_retrieval_service() -> RAGRetrievalService:
    """Get or create the RAG retrieval service singleton.

    Returns:
        RAGRetrievalService instance
    """
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGRetrievalService()
    return _rag_service
