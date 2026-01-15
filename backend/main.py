"""Main FastAPI application for PM Agent with Vector Database support."""
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Load environment variables
load_dotenv()

from api.vector_db import router as vector_db_router
from api.v1.auth import router as auth_router
from app.api.routers import chat_router
from services.vector_db_service import get_vector_db_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown."""
    # Startup
    print("Starting PM Agent with Vector Database...")
    service = get_vector_db_service()
    yield
    # Shutdown
    await service.close()
    print("PM Agent shut down")


# Create FastAPI application
app = FastAPI(
    title="PM Agent API",
    description="AI-powered Product Management Assistant API with Vector Database support",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(vector_db_router)
app.include_router(auth_router, prefix="/api/v1/auth")
app.include_router(chat_router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "PM Agent API",
        "version": "1.0.0",
        "description": "AI-powered Product Management Assistant with Vector Database support",
        "docs_url": "/docs",
        "vector_db_url": "/api/v1/vector-db"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "pm-agent"}


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")

    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=os.getenv("DEBUG", "true").lower() == "true"
    )
