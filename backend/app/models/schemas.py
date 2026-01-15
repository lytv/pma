"""Pydantic models for API requests and responses."""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    version: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class UserStoryRequest(BaseModel):
    """User story generation request."""
    feature_description: str = Field(..., min_length=10, max_length=1000)
    context: Optional[str] = Field(None, max_length=500)
    user_persona: Optional[str] = Field(None, max_length=200)


class UserStoryResponse(BaseModel):
    """User story generation response."""
    user_story: str
    acceptance_criteria: List[str]
    priority: str
    estimated_effort: str


class FeatureRequest(BaseModel):
    """Feature prioritization request."""
    features: List[dict] = Field(..., min_items=1, max_items=50)
    framework: str = Field(default="RICE", pattern="^(RICE|MoSCoW|Kano)$")


class FeatureResponse(BaseModel):
    """Feature prioritization response."""
    ranked_features: List[dict]
    framework_used: str
    total_features: int
