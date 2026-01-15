"""API endpoints for vector database operations."""
from contextlib import asynccontextmanager

from fastapi import APIRouter, HTTPException
from loguru import logger

from vector_db.models import (
    DocumentAddRequest,
    DocumentAddResponse,
    IndexInitRequest,
    IndexInitResponse,
    IndexStats,
    SearchQuery,
    SearchResult,
)
from services.vector_db_service import (
    VectorDatabaseService,
    get_vector_db_service,
)


@asynccontextmanager
async def lifespan(app):
    """Lifespan context manager for the router."""
    service = get_vector_db_service()
    yield
    await service.close()


router = APIRouter(prefix="/api/v1/vector-db", tags=["Vector Database"])


@router.post("/initialize", response_model=IndexInitResponse)
async def initialize_index(request: IndexInitRequest) -> IndexInitResponse:
    """Initialize the FAISS vector database index.

    Args:
        request: Initialization parameters

    Returns:
        IndexInitResponse with initialization status
    """
    try:
        service = get_vector_db_service()

        # Initialize with default or custom parameters
        stats = await service.initialize(
            index_path="./data/faiss_index",
            init_request=request
        )

        return IndexInitResponse(
            success=True,
            message=f"Vector database initialized with {request.index_type} index",
            stats=stats
        )
    except Exception as e:
        logger.error(f"Failed to initialize vector database: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats", response_model=IndexStats)
async def get_stats() -> IndexStats:
    """Get vector database statistics.

    Returns:
        IndexStats with current statistics
    """
    try:
        service = get_vector_db_service()

        if not hasattr(service, '_initialized') or not service._initialized:
            raise HTTPException(status_code=400, detail="Vector database not initialized")

        return await service.get_stats()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/documents", response_model=DocumentAddResponse)
async def add_documents(request: DocumentAddRequest) -> DocumentAddResponse:
    """Add documents to the vector database.

    Args:
        request: Documents to add with batch size

    Returns:
        DocumentAddResponse with addition results
    """
    try:
        service = get_vector_db_service()

        if not hasattr(service, '_initialized') or not service._initialized:
            raise HTTPException(status_code=400, detail="Vector database not initialized")

        result = await service.add_documents(
            documents=request.documents,
            batch_size=request.batch_size
        )

        return DocumentAddResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to add documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search", response_model=SearchResult)
async def search_documents(query: SearchQuery) -> SearchResult:
    """Search for similar documents.

    Args:
        query: Search query with text and parameters

    Returns:
        SearchResult with matching documents
    """
    try:
        service = get_vector_db_service()

        if not hasattr(service, '_initialized') or not service._initialized:
            raise HTTPException(status_code=400, detail="Vector database not initialized")

        return await service.search(query)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to search: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/documents")
async def delete_documents(document_ids: list[str]) -> dict[str, int]:
    """Delete documents from the vector database.

    Args:
        document_ids: List of document IDs to delete

    Returns:
        Dictionary with deleted_count
    """
    try:
        service = get_vector_db_service()

        if not hasattr(service, '_initialized') or not service._initialized:
            raise HTTPException(status_code=400, detail="Vector database not initialized")

        deleted_count = await service.delete_documents(document_ids)

        return {"deleted_count": deleted_count}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/clear")
async def clear_database() -> dict[str, str]:
    """Clear all documents from the vector database.

    Returns:
        Dictionary with status message
    """
    try:
        service = get_vector_db_service()

        if not hasattr(service, '_initialized') or not service._initialized:
            raise HTTPException(status_code=400, detail="Vector database not initialized")

        success = await service.clear()

        if success:
            return {"status": "success", "message": "Vector database cleared"}
        else:
            raise HTTPException(status_code=500, detail="Failed to clear database")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to clear database: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint for the vector database.

    Returns:
        Dictionary with health status
    """
    try:
        service = get_vector_db_service()

        if not hasattr(service, '_initialized') or not service._initialized:
            return {"status": "not_initialized", "detail": "Vector database not initialized"}

        stats = await service.get_stats()

        return {
            "status": "healthy",
            "total_documents": str(stats.total_documents),
            "index_type": stats.index_type
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {"status": "unhealthy", "error": str(e)}
