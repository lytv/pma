"""Unit tests for FAISS Vector Database implementation."""
import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime
import numpy as np
import faiss

from vector_db.models import (
    Document,
    DocumentCreate,
    SearchQuery,
    IndexStats,
    SearchResult,
)
from vector_db.faiss_manager import FAISSIndexManager
from services.embedding_service import EmbeddingService


class TestFAISSIndexManager:
    """Test cases for FAISSIndexManager."""

    def test_create_flat_index(self, tmp_path):
        """Test creating a flat FAISS index."""
        index_manager = FAISSIndexManager(
            index_path=str(tmp_path / "test_index"),
            dimension=128,
            index_type="Flat"
        )

        index_manager.initialize(recreate=True)
        stats = index_manager.get_stats()

        assert stats['total_documents'] == 0
        assert stats['dimension'] == 128
        assert stats['index_type'] == "Flat"
        assert stats['is_empty'] is True

    def test_add_vectors(self, tmp_path):
        """Test adding vectors to the index."""
        index_manager = FAISSIndexManager(
            index_path=str(tmp_path / "test_index"),
            dimension=128,
            index_type="Flat"
        )

        index_manager.initialize(recreate=True)

        # Generate test vectors
        vectors = np.random.random((5, 128)).astype(np.float32)
        metadata = [
            {'id': f'doc_{i}', 'content': f'Document {i}'}
            for i in range(5)
        ]

        ids = index_manager.add_vectors(vectors.tolist(), metadata)

        assert len(ids) == 5
        assert index_manager.index.ntotal == 5

    def test_search_vectors(self, tmp_path):
        """Test searching for similar vectors."""
        index_manager = FAISSIndexManager(
            index_path=str(tmp_path / "test_index"),
            dimension=128,
            index_type="Flat"
        )

        index_manager.initialize(recreate=True)

        # Add test vectors
        vectors = np.random.random((10, 128)).astype(np.float32)
        metadata = [{'id': f'doc_{i}', 'content': f'Document {i}'} for i in range(10)]
        index_manager.add_vectors(vectors.tolist(), metadata)

        # Search
        query = np.random.random(128).astype(np.float32)
        distances, ids = index_manager.search(query, k=3)

        assert len(distances) == 3
        assert len(ids) == 3
        assert all(d >= -1 and d <= 1 for d in distances)  # Inner product range

    def test_save_and_load(self, tmp_path):
        """Test saving and loading the index."""
        index_path = tmp_path / "test_index"

        # Create and populate index
        manager1 = FAISSIndexManager(
            index_path=str(index_path),
            dimension=64,
            index_type="Flat"
        )
        manager1.initialize(recreate=True)
        vectors = np.random.random((3, 64)).astype(np.float32)
        metadata = [{'id': f'doc_{i}'} for i in range(3)]
        manager1.add_vectors(vectors.tolist(), metadata)
        manager1.save()

        # Load in new manager
        manager2 = FAISSIndexManager(
            index_path=str(index_path),
            dimension=64,
            index_type="Flat"
        )
        manager2.initialize(recreate=False)

        assert manager2.index.ntotal == 3

    def test_clear_index(self, tmp_path):
        """Test clearing the index."""
        index_manager = FAISSIndexManager(
            index_path=str(tmp_path / "test_index"),
            dimension=64,
            index_type="Flat"
        )

        index_manager.initialize(recreate=True)
        vectors = np.random.random((5, 64)).astype(np.float32)
        metadata = [{'id': f'doc_{i}'} for i in range(5)]
        index_manager.add_vectors(vectors.tolist(), metadata)

        assert index_manager.index.ntotal == 5

        index_manager.clear()
        assert index_manager.index.ntotal == 0

    def test_get_stats(self, tmp_path):
        """Test getting index statistics."""
        index_manager = FAISSIndexManager(
            index_path=str(tmp_path / "test_index"),
            dimension=64,
            index_type="Flat"
        )

        index_manager.initialize(recreate=True)

        stats = index_manager.get_stats()
        assert stats['total_documents'] == 0
        assert stats['dimension'] == 64
        assert stats['is_empty'] is True

    def test_get_metadata(self, tmp_path):
        """Test getting metadata for a vector."""
        index_manager = FAISSIndexManager(
            index_path=str(tmp_path / "test_index"),
            dimension=64,
            index_type="Flat"
        )

        index_manager.initialize(recreate=True)
        vectors = np.random.random((1, 64)).astype(np.float32)
        metadata = [{'id': 'test_doc', 'content': 'Test content'}]
        ids = index_manager.add_vectors(vectors.tolist(), metadata)

        retrieved = index_manager.get_metadata(ids[0])
        assert retrieved['id'] == 'test_doc'


class TestDocumentModels:
    """Test cases for document models."""

    def test_document_create(self):
        """Test creating a document."""
        doc = DocumentCreate(
            content="Test content",
            metadata={"category": "test"}
        )

        assert doc.content == "Test content"
        assert doc.metadata["category"] == "test"

    def test_search_query(self):
        """Test search query model."""
        query = SearchQuery(
            query="test search",
            k=10,
            filter_metadata={"category": "test"}
        )

        assert query.query == "test search"
        assert query.k == 10

    def test_index_stats(self):
        """Test index stats model."""
        stats = IndexStats(
            total_documents=100,
            dimension=1536,
            index_type="Flat",
            is_empty=False,
            last_updated=datetime.utcnow()
        )

        assert stats.total_documents == 100
        assert stats.dimension == 1536


class TestEmbeddingService:
    """Test cases for EmbeddingService (mocked)."""

    @pytest.mark.asyncio
    async def test_embed_text_mock(self):
        """Test text embedding with mock."""
        with patch('services.embedding_service.OpenAIEmbeddings') as mock:
            mock_instance = MagicMock()
            mock_instance.embed_query.return_value = [0.1] * 1536
            mock.return_value = mock_instance

            service = EmbeddingService(dimension=1536)
            embedding = await service.embed_text("test")

            assert len(embedding) == 1536

    @pytest.mark.asyncio
    async def test_embed_documents_mock(self):
        """Test document embedding with mock."""
        with patch('services.embedding_service.OpenAIEmbeddings') as mock:
            mock_instance = MagicMock()
            mock_instance.embed_documents.return_value = [[0.1] * 1536, [0.2] * 1536]
            mock.return_value = mock_instance

            service = EmbeddingService(dimension=1536)
            embeddings = await service.embed_documents(["doc1", "doc2"])

            assert len(embeddings) == 2
            assert len(embeddings[0]) == 1536


# Pytest fixtures
@pytest.fixture
def tmp_path(tmpdir):
    """Provide a temporary directory."""
    return tmpdir


@pytest.fixture
def sample_vectors():
    """Provide sample vectors for testing."""
    return np.random.random((5, 128)).astype(np.float32)


@pytest.fixture
def sample_metadata():
    """Provide sample metadata for testing."""
    return [{'id': f'doc_{i}', 'content': f'Document {i}'} for i in range(5)]


# Run tests with: pytest backend/tests/test_vector_db.py -v
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
