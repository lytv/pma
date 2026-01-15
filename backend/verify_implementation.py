#!/usr/bin/env python3
"""
Simple verification script for FAISS Vector Database implementation.
This script tests the core functionality without needing external dependencies.
"""
import sys
from pathlib import Path
import numpy as np
from datetime import datetime

# Add backend to path
backend_path = Path(__file__).parent
sys.path.insert(0, str(backend_path))


def test_faiss_index_manager():
    """Test FAISS Index Manager functionality."""
    print("\n" + "="*60)
    print("TESTING: FAISS Index Manager")
    print("="*60)

    try:
        import faiss
        from vector_db.faiss_manager import FAISSIndexManager
        from vector_db.models import DocumentCreate, SearchQuery, IndexStats

        # Create temp directory for index
        import tempfile
        with tempfile.TemporaryDirectory() as tmp_dir:
            print(f"\n✓ Using temp directory: {tmp_dir}")

            # Test 1: Create and initialize index
            print("\n1. Creating Flat index...")
            index_manager = FAISSIndexManager(
                index_path=f"{tmp_dir}/test_index",
                dimension=128,
                index_type="Flat"
            )
            index_manager.initialize(recreate=True)
            stats = index_manager.get_stats()
            assert stats['total_documents'] == 0
            assert stats['dimension'] == 128
            assert stats['is_empty'] is True
            print("   ✓ Flat index created successfully")
            print(f"   Stats: {stats}")

            # Test 2: Add vectors
            print("\n2. Adding test vectors...")
            vectors = np.random.random((5, 128)).astype(np.float32)
            metadata = [
                {'id': f'doc_{i}', 'content': f'Document {i}', 'category': 'test'}
                for i in range(5)
            ]
            ids = index_manager.add_vectors(vectors.tolist(), metadata)
            assert len(ids) == 5
            assert index_manager.index.ntotal == 5
            print(f"   ✓ Added {len(ids)} vectors successfully")
            print(f"   Total vectors in index: {index_manager.index.ntotal}")

            # Test 3: Search vectors
            print("\n3. Searching for similar vectors...")
            query_vector = np.random.random(128).astype(np.float32)
            distances, search_ids = index_manager.search(query_vector, k=3)
            assert len(distances) == 3
            assert len(search_ids) == 3
            print(f"   ✓ Search completed successfully")
            print(f"   Found {len(search_ids)} similar vectors")
            print(f"   Distance range: [{min(distances):.3f}, {max(distances):.3f}]")

            # Test 4: Save and load
            print("\n4. Saving and loading index...")
            index_manager.save()
            index_manager2 = FAISSIndexManager(
                index_path=f"{tmp_dir}/test_index",
                dimension=128,
                index_type="Flat"
            )
            index_manager2.initialize(recreate=False)
            assert index_manager2.index.ntotal == 5
            print("   ✓ Index saved and loaded successfully")
            print(f"   Loaded {index_manager2.index.ntotal} vectors")

            # Test 5: Get metadata
            print("\n5. Retrieving metadata...")
            meta = index_manager.get_metadata(ids[0])
            assert meta is not None
            assert meta['id'] == 'doc_0'
            print(f"   ✓ Metadata retrieved: {meta['id']}")

            # Test 6: Clear index
            print("\n6. Clearing index...")
            index_manager.clear()
            assert index_manager.index.ntotal == 0
            print("   ✓ Index cleared successfully")

            # Test with different index types
            print("\n7. Testing IVF index type...")
            ivf_manager = FAISSIndexManager(
                index_path=f"{tmp_dir}/test_ivf",
                dimension=64,
                index_type="IVF"
            )
            ivf_manager.initialize(recreate=True)
            stats = ivf_manager.get_stats()
            assert stats['index_type'] == "IVF"
            print("   ✓ IVF index created successfully")

            print("\n8. Testing HNSW index type...")
            hnsw_manager = FAISSIndexManager(
                index_path=f"{tmp_dir}/test_hnsw",
                dimension=64,
                index_type="HNSW"
            )
            hnsw_manager.initialize(recreate=True)
            stats = hnsw_manager.get_stats()
            assert stats['index_type'] == "HNSW"
            print("   ✓ HNSW index created successfully")

        print("\n" + "="*60)
        print("✓ ALL FAISS INDEX MANAGER TESTS PASSED")
        print("="*60)
        return True

    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_models():
    """Test Pydantic models."""
    print("\n" + "="*60)
    print("TESTING: Pydantic Models")
    print("="*60)

    try:
        from vector_db.models import (
            Document,
            DocumentCreate,
            DocumentWithScore,
            SearchQuery,
            IndexStats,
            SearchResult,
        )
        from datetime import datetime

        # Test DocumentCreate
        print("\n1. Testing DocumentCreate...")
        doc_create = DocumentCreate(
            content="Test content",
            metadata={"category": "test", "priority": 1}
        )
        assert doc_create.content == "Test content"
        assert doc_create.metadata["category"] == "test"
        print("   ✓ DocumentCreate works")

        # Test Document
        print("\n2. Testing Document...")
        doc = Document(
            id="test-id",
            content="Test content",
            embedding_id=0,
            metadata={"category": "test"},
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        assert doc.id == "test-id"
        print("   ✓ Document model works")

        # Test DocumentWithScore
        print("\n3. Testing DocumentWithScore...")
        doc_with_score = DocumentWithScore(
            **doc.model_dump(),
            score=0.95
        )
        assert doc_with_score.score == 0.95
        print("   ✓ DocumentWithScore works")

        # Test SearchQuery
        print("\n4. Testing SearchQuery...")
        query = SearchQuery(
            query="test search",
            k=10,
            filter_metadata={"category": "test"}
        )
        assert query.query == "test search"
        assert query.k == 10
        print("   ✓ SearchQuery works")

        # Test IndexStats
        print("\n5. Testing IndexStats...")
        stats = IndexStats(
            total_documents=100,
            dimension=1536,
            index_type="Flat",
            is_empty=False,
            last_updated=datetime.utcnow()
        )
        assert stats.total_documents == 100
        assert stats.dimension == 1536
        print("   ✓ IndexStats works")

        # Test SearchResult
        print("\n6. Testing SearchResult...")
        result = SearchResult(
            query="test",
            documents=[],
            total_results=0,
            search_time_ms=10.5
        )
        assert result.query == "test"
        assert result.search_time_ms == 10.5
        print("   ✓ SearchResult works")

        print("\n" + "="*60)
        print("✓ ALL MODEL TESTS PASSED")
        print("="*60)
        return True

    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_embedding_service():
    """Test Embedding Service (mocked)."""
    print("\n" + "="*60)
    print("TESTING: Embedding Service (Mock)")
    print("="*60)

    try:
        from unittest.mock import MagicMock, patch
        from services.embedding_service import EmbeddingService
        import asyncio

        print("\n1. Testing EmbeddingService initialization...")
        with patch('services.embedding_service.OpenAIEmbeddings') as mock:
            mock_instance = MagicMock()
            mock_instance.embed_query.return_value = [0.1] * 1536
            mock_instance.embed_documents.return_value = [[0.1] * 1536, [0.2] * 1536]
            mock.return_value = mock_instance

            service = EmbeddingService(model="test-model", dimension=1536)
            info = service.get_model_info()
            assert info['model'] == 'test-model'
            assert info['dimension'] == 1536
            print("   ✓ EmbeddingService initialized")

        print("\n" + "="*60)
        print("✓ EMBEDDING SERVICE TESTS PASSED")
        print("="*60)
        return True

    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all verification tests."""
    print("\n" + "="*60)
    print("FAISS VECTOR DATABASE IMPLEMENTATION VERIFICATION")
    print("="*60)

    results = []

    # Run tests
    results.append(("Models", test_models()))
    results.append(("FAISS Index Manager", test_faiss_index_manager()))
    results.append(("Embedding Service", test_embedding_service()))

    # Summary
    print("\n" + "="*60)
    print("VERIFICATION SUMMARY")
    print("="*60)

    all_passed = True
    for name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{name:.<40} {status}")
        if not passed:
            all_passed = False

    print("="*60)

    if all_passed:
        print("\n🎉 ALL TESTS PASSED! FAISS Vector Database implementation is working correctly.")
        print("\nFeatures verified:")
        print("  • FAISS index creation and management")
        print("  • Vector addition and similarity search")
        print("  • Index persistence (save/load)")
        print("  • Pydantic models for documents and queries")
        print("  • Multiple index types (Flat, IVF, HNSW)")
        print("  • Metadata management")
        print("\nTo use the API:")
        print("  1. Start backend: cd backend && python main.py")
        print("  2. Open API docs: http://localhost:8000/docs")
        print("  3. Initialize index: POST /api/v1/vector-db/initialize")
        print("  4. Add documents: POST /api/v1/vector-db/documents")
        print("  5. Search: POST /api/v1/vector-db/search")
        return 0
    else:
        print("\n❌ SOME TESTS FAILED. Please review the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
