"""FAISS index manager for loading, saving, and managing FAISS indexes."""
import os
from datetime import datetime
from pathlib import Path
from typing import Any

import faiss
from loguru import logger


class FAISSIndexManager:
    """Manages FAISS vector index operations."""

    def __init__(self, index_path: str, dimension: int = 1536, index_type: str = "Flat"):
        """Initialize the FAISS index manager.

        Args:
            index_path: Path to store/load the FAISS index
            dimension: Embedding vector dimension
            index_type: Type of FAISS index (Flat, IVF, HNSW)
        """
        self.index_path = Path(index_path)
        self.dimension = dimension
        self.index_type = index_type
        self.index: faiss.Index | None = None
        self.id_to_metadata: dict[int, dict[str, Any]] = {}
        self._last_updated: datetime | None = None

    def _create_index(self) -> faiss.Index:
        """Create a new FAISS index based on index_type.

        Returns:
            Configured FAISS index
        """
        if self.index_type == "Flat":
            # Flat index with inner product (cosine similarity with normalized vectors)
            return faiss.IndexFlatIP(self.dimension)
        elif self.index_type == "IVF":
            # IVF (Inverted File) index for faster search with large datasets
            quantizer = faiss.IndexFlatIP(self.dimension)
            return faiss.IndexIVFFlat(quantizer, self.dimension, 100)
        elif self.index_type == "HNSW":
            # Hierarchical Navigable Small World graph for approximate nearest neighbor search
            return faiss.IndexHNSWFlat(self.dimension, 32)
        else:
            logger.warning(f"Unknown index type {self.index_type}, defaulting to Flat")
            return faiss.IndexFlatIP(self.dimension)

    def initialize(self, recreate: bool = False) -> bool:
        """Initialize or load the FAISS index.

        Args:
            recreate: If True, recreate the index even if it exists

        Returns:
            True if index was initialized successfully
        """
        try:
            # Create directory if it doesn't exist
            self.index_path.parent.mkdir(parents=True, exist_ok=True)

            index_file = self.index_path / "index.bin"
            metadata_file = self.index_path / "metadata.pkl"

            if not recreate and index_file.exists():
                # Load existing index
                logger.info(f"Loading existing FAISS index from {self.index_path}")
                self.index = faiss.read_index(str(index_file))

                # Load metadata
                if metadata_file.exists():
                    import pickle
                    with open(metadata_file, 'rb') as f:
                        metadata = pickle.load(f)
                        self.id_to_metadata = metadata.get('id_to_metadata', {})
                        self._last_updated = metadata.get('last_updated')
            else:
                # Create new index
                logger.info(f"Creating new FAISS index at {self.index_path}")
                self.index = self._create_index()
                self.id_to_metadata = {}
                self._last_updated = datetime.utcnow()

            logger.info(f"FAISS index initialized: {self.index.ntotal} vectors, type={self.index_type}")
            return True

        except Exception as e:
            logger.error(f"Failed to initialize FAISS index: {e}")
            raise

    def save(self) -> bool:
        """Persist the FAISS index and metadata to disk.

        Returns:
            True if saved successfully
        """
        try:
            if self.index is None:
                logger.error("Cannot save: index is not initialized")
                return False

            # Create directory if it doesn't exist
            self.index_path.mkdir(parents=True, exist_ok=True)

            # Save index
            index_file = self.index_path / "index.bin"
            faiss.write_index(self.index, str(index_file))

            # Save metadata
            import pickle
            metadata_file = self.index_path / "metadata.pkl"
            metadata = {
                'id_to_metadata': self.id_to_metadata,
                'last_updated': datetime.utcnow(),
                'dimension': self.dimension,
                'index_type': self.index_type
            }
            with open(metadata_file, 'wb') as f:
                pickle.dump(metadata, f)

            self._last_updated = metadata['last_updated']
            logger.info(f"FAISS index saved to {self.index_path}")
            return True

        except Exception as e:
            logger.error(f"Failed to save FAISS index: {e}")
            raise

    def add_vectors(self, vectors: list[list[float]], metadata: list[dict[str, Any]]) -> list[int]:
        """Add vectors to the index.

        Args:
            vectors: List of embedding vectors
            metadata: List of metadata dictionaries for each vector

        Returns:
            List of IDs assigned to the vectors
        """
        if self.index is None:
            raise ValueError("Index is not initialized")

        # Validate inputs
        if len(vectors) != len(metadata):
            raise ValueError(f"Number of vectors ({len(vectors)}) must match metadata ({len(metadata)})")

        # Convert to numpy array (FAISS requires float32)
        import numpy as np
        vectors_array = np.array(vectors, dtype=np.float32)

        # Normalize for cosine similarity (for inner product index)
        faiss.normalize_L2(vectors_array)

        # Get starting ID
        start_id = self.index.ntotal
        ids = list(range(start_id, start_id + len(vectors)))

        # Add to index
        self.index.add(vectors_array)

        # Store metadata
        for i, meta in enumerate(metadata):
            self.id_to_metadata[ids[i]] = meta

        self._last_updated = datetime.utcnow()
        logger.info(f"Added {len(vectors)} vectors to FAISS index, total: {self.index.ntotal}")

        return ids

    def search(
        self,
        query_vector: list[float],
        k: int = 5,
        filter_metadata: dict[str, Any] | None = None
    ) -> tuple[list[list[float]], list[list[int]]]:
        """Search for similar vectors.

        Args:
            query_vector: Query embedding vector
            k: Number of results to return
            filter_metadata: Optional metadata filters (not yet implemented)

        Returns:
            Tuple of (distances, IDs) from search
        """
        if self.index is None:
            raise ValueError("Index is not initialized")

        if self.index.ntotal == 0:
            logger.warning("Searching in empty index")
            return [], []

        import numpy as np
        query_array = np.array([query_vector], dtype=np.float32)
        faiss.normalize_L2(query_array)

        # Search (get k+1 to potentially filter out self)
        k_search = min(k + 1, self.index.ntotal)
        distances, ids = self.index.search(query_array, k_search)

        # Filter out if needed (for future implementation)
        # For now, just return top k results
        return distances[0][:k], ids[0][:k]

    def delete(self, ids: list[int]) -> int:
        """Delete vectors by ID.

        Note: FAISS doesn't support efficient deletion, so we mark as deleted
        in metadata and optionally rebuild the index periodically.

        Args:
            ids: List of IDs to delete

        Returns:
            Number of vectors marked as deleted
        """
        deleted_count = 0
        for id in ids:
            if id in self.id_to_metadata:
                self.id_to_metadata[id]['is_deleted'] = True
                deleted_count += 1

        logger.info(f"Marked {deleted_count} vectors as deleted")
        return deleted_count

    def get_stats(self) -> dict[str, Any]:
        """Get index statistics.

        Returns:
            Dictionary with index statistics
        """
        if self.index is None:
            return {
                'total_documents': 0,
                'dimension': self.dimension,
                'index_type': self.index_type,
                'is_empty': True,
                'last_updated': None
            }

        # Count non-deleted documents
        active_count = sum(
            1 for meta in self.id_to_metadata.values()
            if not meta.get('is_deleted', False)
        )

        return {
            'total_documents': active_count,
            'dimension': self.dimension,
            'index_type': self.index_type,
            'is_empty': self.index.ntotal == 0,
            'last_updated': self._last_updated
        }

    def clear(self) -> bool:
        """Clear all vectors from the index.

        Returns:
            True if cleared successfully
        """
        try:
            self.index = self._create_index()
            self.id_to_metadata = {}
            self._last_updated = datetime.utcnow()
            logger.info("FAISS index cleared")
            return True
        except Exception as e:
            logger.error(f"Failed to clear FAISS index: {e}")
            raise

    def get_metadata(self, id: int) -> dict[str, Any] | None:
        """Get metadata for a specific vector ID.

        Args:
            id: Vector ID

        Returns:
            Metadata dictionary or None if not found
        """
        return self.id_to_metadata.get(id)
