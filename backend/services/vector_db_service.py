"""Vector database service combining FAISS index manager and embedding service."""
import asyncio
import time
import uuid
from datetime import datetime
from typing import Any

from loguru import logger

from services.embedding_service import (
    EmbeddingService,
    close_embedding_service,
    get_embedding_service,
)
from vector_db.faiss_manager import FAISSIndexManager
from vector_db.models import (
    Document,
    DocumentCreate,
    DocumentWithScore,
    IndexInitRequest,
    IndexStats,
    SearchQuery,
    SearchResult,
)


class VectorDatabaseService:
    """Service for managing vector database operations."""

    def __init__(
        self,
        embedding_service: EmbeddingService | None = None,
        faiss_manager: FAISSIndexManager | None = None
    ):
        """Initialize the vector database service.

        Args:
            embedding_service: Embedding service instance
            faiss_manager: FAISS index manager instance
        """
        self.embedding_service = embedding_service or get_embedding_service()
        self.faiss_manager = faiss_manager
        self._initialized = False

    async def initialize(
        self,
        index_path: str = "./data/faiss_index",
        init_request: IndexInitRequest | None = None
    ) -> IndexStats:
        """Initialize the vector database.

        Args:
            index_path: Path to store the FAISS index
            init_request: Optional initialization parameters

        Returns:
            IndexStats with current index information
        """
        if init_request is None:
            init_request = IndexInitRequest()

        # Create FAISS manager
        self.faiss_manager = FAISSIndexManager(
            index_path=index_path,
            dimension=init_request.dimension,
            index_type=init_request.index_type
        )

        # Initialize the index
        self.faiss_manager.initialize(recreate=False)

        self._initialized = True
        logger.info(f"Vector database initialized at {index_path}")

        return await self.get_stats()

    async def add_documents(
        self,
        documents: list[DocumentCreate],
        batch_size: int = 100
    ) -> dict[str, Any]:
        """Add documents to the vector database.

        Args:
            documents: List of documents to add
            batch_size: Batch size for embedding generation

        Returns:
            Dictionary with added_count and document_ids
        """
        if not self._initialized or self.faiss_manager is None:
            raise ValueError("Vector database not initialized")

        start_time = time.time()
        added_ids = []

        # Process in batches
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            batch_ids = await self._add_batch(batch)
            added_ids.extend(batch_ids)

            logger.info(f"Processed batch {i // batch_size + 1}/{(len(documents) - 1) // batch_size + 1}")

        # Save index to disk
        self.faiss_manager.save()

        processing_time = (time.time() - start_time) * 1000  # Convert to ms

        return {
            "added_count": len(added_ids),
            "document_ids": added_ids,
            "processing_time_ms": processing_time
        }

    async def _add_batch(self, documents: list[DocumentCreate]) -> list[str]:
        """Add a batch of documents to the index.

        Args:
            documents: Batch of documents to add

        Returns:
            List of document IDs
        """
        # Extract content and metadata
        contents = [doc.content for doc in documents]
        metadata_list = [doc.metadata for doc in documents]

        # Generate embeddings
        embeddings = await self.embedding_service.embed_documents(contents)

        # Generate document IDs
        doc_ids = [str(uuid.uuid4()) for _ in documents]

        # Create metadata with document ID
        full_metadata = []
        for meta, doc_id in zip(metadata_list, doc_ids):
            meta_copy = meta.copy()
            meta_copy['document_id'] = doc_id
            meta_copy['created_at'] = datetime.utcnow().isoformat()
            full_metadata.append(meta_copy)

        # Add to FAISS index
        faiss_ids = self.faiss_manager.add_vectors(embeddings, full_metadata)

        return doc_ids

    async def search(self, query: SearchQuery) -> SearchResult:
        """Search for similar documents.

        Args:
            query: Search query with query text and parameters

        Returns:
            SearchResult with matching documents and scores
        """
        if not self._initialized or self.faiss_manager is None:
            raise ValueError("Vector database not initialized")

        start_time = time.time()

        # Generate query embedding
        query_embedding = await self.embedding_service.embed_query(query.query)

        # Search FAISS index
        distances, faiss_ids = self.faiss_manager.search(
            query_embedding,
            k=query.k,
            filter_metadata=query.filter_metadata
        )

        # Build results
        documents_with_scores = []
        for id, distance in zip(faiss_ids, distances):
            # Get metadata
            metadata = self.faiss_manager.get_metadata(id) or {}

            # Skip deleted documents
            if metadata.get('is_deleted', False):
                continue

            # Create document
            doc = Document(
                id=metadata.get('document_id', str(id)),
                content=metadata.get('content', ''),
                embedding_id=id,
                metadata={k: v for k, v in metadata.items() if k != 'document_id'},
                created_at=datetime.fromisoformat(metadata.get('created_at', datetime.utcnow().isoformat())),
                updated_at=datetime.utcnow()
            )

            # Convert FAISS distance to similarity score (0-1)
            # FAISS Inner Product: higher is better, range [-1, 1]
            # Convert to 0-1 range
            score = max(0, (distance + 1) / 2)

            documents_with_scores.append(DocumentWithScore(**doc.model_dump(), score=score))

        search_time = (time.time() - start_time) * 1000

        return SearchResult(
            query=query.query,
            documents=documents_with_scores,
            total_results=len(documents_with_scores),
            search_time_ms=search_time
        )

    async def get_stats(self) -> IndexStats:
        """Get vector database statistics.

        Returns:
            IndexStats with current statistics
        """
        if self.faiss_manager is None:
            raise ValueError("Vector database not initialized")

        stats = self.faiss_manager.get_stats()

        return IndexStats(
            total_documents=stats['total_documents'],
            dimension=stats['dimension'],
            index_type=stats['index_type'],
            is_empty=stats['is_empty'],
            last_updated=stats['last_updated']
        )

    async def delete_documents(self, document_ids: list[str]) -> int:
        """Delete documents from the vector database.

        Args:
            document_ids: List of document IDs to delete

        Returns:
            Number of documents deleted
        """
        if not self._initialized or self.faiss_manager is None:
            raise ValueError("Vector database not initialized")

        # Find FAISS IDs for the document IDs
        faiss_ids = []
        for id_int, metadata in self.faiss_manager.id_to_metadata.items():
            if metadata.get('document_id') in document_ids:
                faiss_ids.append(id_int)

        # Mark as deleted
        deleted_count = self.faiss_manager.delete(faiss_ids)

        # Save index
        self.faiss_manager.save()

        return deleted_count

    async def clear(self) -> bool:
        """Clear all documents from the vector database.

        Returns:
            True if cleared successfully
        """
        if self.faiss_manager is None:
            raise ValueError("Vector database not initialized")

        success = self.faiss_manager.clear()
        if success:
            self.faiss_manager.save()

        return success

    async def close(self):
        """Clean up resources."""
        await close_embedding_service()


# Singleton instance
_vector_db_service: VectorDatabaseService | None = None


def get_vector_db_service() -> VectorDatabaseService:
    """Get or create the vector database service singleton.

    Returns:
        VectorDatabaseService instance
    """
    global _vector_db_service
    if _vector_db_service is None:
        _vector_db_service = VectorDatabaseService()
    return _vector_db_service


async def close_vector_db_service():
    """Close the vector database service singleton."""
    global _vector_db_service
    if _vector_db_service is not None:
        await _vector_db_service.close()
        _vector_db_service = None
