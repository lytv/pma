"""Document embedding service using LangChain and OpenAI embeddings."""
import asyncio
import os
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from langchain_openai import OpenAIEmbeddings
from loguru import logger


class EmbeddingService:
    """Service for generating document embeddings using LangChain."""

    def __init__(
        self,
        model: str = "text-embedding-3-small",
        dimension: int = 1536,
        api_key: str | None = None
    ):
        """Initialize the embedding service.

        Args:
            model: Embedding model name
            dimension: Embedding dimension
            api_key: OpenAI API key (optional, uses env var if not provided)
        """
        self.model = model
        self.dimension = dimension
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")

        # Initialize LangChain embedding model
        self.embeddings = OpenAIEmbeddings(
            model=model,
            api_key=self.api_key,
            dimensions=dimension
        )

        # Thread pool for async operations
        self.executor = ThreadPoolExecutor(max_workers=4)
        logger.info(f"Embedding service initialized with model: {model}, dimension: {dimension}")

    async def embed_text(self, text: str) -> list[float]:
        """Generate embedding for a single text.

        Args:
            text: Text to embed

        Returns:
            Embedding vector
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor,
            self._embed_sync,
            text
        )

    def _embed_sync(self, text: str) -> list[float]:
        """Synchronous embedding generation.

        Args:
            text: Text to embed

        Returns:
            Embedding vector
        """
        try:
            embedding = self.embeddings.embed_query(text)
            return embedding
        except Exception as e:
            logger.error(f"Failed to embed text: {e}")
            raise

    async def embed_documents(self, documents: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple documents.

        Args:
            documents: List of documents to embed

        Returns:
            List of embedding vectors
        """
        if not documents:
            return []

        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor,
            self._embed_documents_sync,
            documents
        )

    def _embed_documents_sync(self, documents: list[str]) -> list[list[float]]:
        """Synchronous batch embedding generation.

        Args:
            documents: List of documents to embed

        Returns:
            List of embedding vectors
        """
        try:
            embeddings = self.embeddings.embed_documents(documents)
            logger.info(f"Generated embeddings for {len(documents)} documents")
            return embeddings
        except Exception as e:
            logger.error(f"Failed to embed documents: {e}")
            raise

    async def embed_query(self, query: str) -> list[float]:
        """Generate embedding for a search query.

        Args:
            query: Search query

        Returns:
            Query embedding vector
        """
        return await self.embed_text(query)

    def get_model_info(self) -> dict[str, Any]:
        """Get information about the embedding model.

        Returns:
            Dictionary with model information
        """
        return {
            "model": self.model,
            "dimension": self.dimension,
            "embedding_type": "text-embedding-3-small" if "3-small" in self.model else "custom"
        }

    async def close(self):
        """Clean up resources."""
        self.executor.shutdown(wait=True)
        logger.info("Embedding service closed")


# Singleton instance for the application
_embedding_service: EmbeddingService | None = None


def get_embedding_service(
    model: str = "text-embedding-3-small",
    dimension: int = 1536
) -> EmbeddingService:
    """Get or create the embedding service singleton.

    Args:
        model: Embedding model name
        dimension: Embedding dimension

    Returns:
        EmbeddingService instance
    """
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService(model=model, dimension=dimension)
    return _embedding_service


async def close_embedding_service():
    """Close the embedding service singleton."""
    global _embedding_service
    if _embedding_service is not None:
        await _embedding_service.close()
        _embedding_service = None
