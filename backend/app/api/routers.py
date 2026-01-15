"""API router configuration."""
from fastapi import APIRouter
from app.api import health, stories, features

api_router = APIRouter()

# Include all route modules
api_router.include_router(health.router, prefix="/v1", tags=["Health"])
api_router.include_router(stories.router, prefix="/v1", tags=["User Stories"])
api_router.include_router(features.router, prefix="/v1", tags=["Features"])
