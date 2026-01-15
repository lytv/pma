"""API v1 router configuration."""
from fastapi import APIRouter
from backend.app.routers import conversation

api_router = APIRouter()

# Include routers
api_router.include_router(
    conversation.router,
    prefix="/conversations",
    tags=["Conversations"],
)
