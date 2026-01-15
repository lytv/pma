"""Main FastAPI application entry point."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logging import setup_logging
from app.api import health, stories, features

# Setup logging
logger = setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info(f"Starting {settings.APP_NAME} in {settings.ENVIRONMENT} mode")
    logger.info("PM Agent Backend initialized successfully")
    yield
    # Shutdown
    logger.info("Shutting down PM Agent Backend")


# Create FastAPI application
app = FastAPI(
    title="PM Agent API",
    description="AI-powered Product Management Assistant API",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Include routers
app.include_router(health.router, prefix="/api/v1", tags=["Health"])
app.include_router(stories.router, prefix="/api/v1", tags=["User Stories"])
app.include_router(features.router, prefix="/api/v1", tags=["Features"])


@app.get("/")
async def root():
    """Root endpoint - redirects to API documentation."""
    return {
        "name": "PM Agent",
        "version": "1.0.0",
        "description": "AI-powered Product Management Assistant",
        "documentation": "/api/docs",
        "health": "/api/v1/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
