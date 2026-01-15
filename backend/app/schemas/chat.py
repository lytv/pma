"""Chat API schemas for request and response models."""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class MessageBase(BaseModel):
    """Base message schema with common fields."""
    content: str = Field(..., min_length=1, description="Message content")
    role: str = Field(..., description="Message role: 'user' or 'assistant'")


class MessageCreate(MessageBase):
    """Schema for creating a new message."""
    pass


class MessageResponse(MessageBase):
    """Schema for message response."""
    id: int
    conversation_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class MessageWithContext(MessageResponse):
    """Message with context information."""
    context_used: Optional[List[str]] = None
    token_count: Optional[int] = None


class ConversationBase(BaseModel):
    """Base conversation schema with common fields."""
    title: Optional[str] = Field(None, max_length=200, description="Conversation title")


class ConversationCreate(ConversationBase):
    """Schema for creating a new conversation."""
    pass


class ConversationUpdate(BaseModel):
    """Schema for updating a conversation."""
    title: Optional[str] = Field(None, max_length=200, description="Conversation title")


class ConversationListResponse(BaseModel):
    """Schema for listing conversations."""
    id: int
    title: Optional[str]
    created_at: datetime
    updated_at: datetime
    message_count: int = 0

    class Config:
        from_attributes = True


class ConversationDetailResponse(ConversationBase):
    """Schema for conversation detail with messages."""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    messages: List[MessageResponse] = []

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    """Schema for chat request."""
    message: str = Field(..., min_length=1, description="User message")
    conversation_id: Optional[int] = Field(None, description="Existing conversation ID")
    context_enabled: bool = Field(default=True, description="Enable RAG context retrieval")
    max_context_docs: int = Field(default=5, ge=1, le=20, description="Maximum context documents")


class ChatResponse(BaseModel):
    """Schema for chat response."""
    conversation_id: int
    message_id: int
    response: str
    message: MessageResponse
    context_used: Optional[List[str]] = None


class ConversationContext(BaseModel):
    """Schema for conversation context."""
    messages: List[MessageResponse]
    total_messages: int
    context_window: int = 10


class ChatHistoryResponse(BaseModel):
    """Schema for chat history response."""
    conversation: ConversationDetailResponse
    has_more: bool
    next_cursor: Optional[int] = None
