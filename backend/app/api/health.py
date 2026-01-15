"""Health check and status endpoints."""
from datetime import datetime
from fastapi import APIRouter
from app.models.schemas import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Check application health status."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        timestamp=datetime.utcnow()
    )


@router.get("/ready")
async def readiness_check():
    """Check if application is ready to accept traffic."""
    return {"status": "ready", "timestamp": datetime.utcnow()}


@router.get("/version")
async def version_info():
    """Get application version information."""
    return {
        "name": "PM Agent Backend",
        "version": "1.0.0",
        "framework": "FastAPI",
        "python_version": "3.11+"
    }
