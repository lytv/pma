"""Chat API router with REST endpoints."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from database import get_db
from app.services import get_chat_service, ChatService
from app.schemas import (
    ConversationCreate,
    ConversationUpdate,
    ChatRequest,
    ChatResponse,
    ConversationListResponse,
    ConversationDetailResponse,
    MessageResponse,
)
from app.core.logging import logger


# Create router with tags for OpenAPI documentation
router = APIRouter(
    prefix="/conversations",
    tags=["Chat & Conversations"]
)


# Placeholder for user authentication
# In production, this would extract user ID from JWT token
async def get_current_user_id() -> int:
    """Placeholder for authentication dependency.

    Returns:
        User ID (placeholder: 1 for now)
    """
    # TODO: Implement actual JWT authentication
    return 1


@router.post(
    "",
    response_model=ConversationListResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new conversation",
    description="Creates a new chat conversation for the authenticated user."
)
async def create_conversation(
    conversation_data: ConversationCreate,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """Create a new conversation.

    Args:
        conversation_data: Conversation creation data
        db: Database session
        user_id: Current user ID

    Returns:
        Created conversation details
    """
    chat_service = get_chat_service(db)
    conversation = chat_service.create_conversation(user_id, conversation_data)

    logger.info(f"Created conversation {conversation.id} for user {user_id}")

    return ConversationListResponse(
        id=conversation.id,
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        message_count=0
    )


@router.get(
    "",
    response_model=List[ConversationListResponse],
    summary="List user's conversations",
    description="Retrieves a paginated list of the authenticated user's conversations."
)
async def list_conversations(
    skip: int = Query(0, ge=0, description="Number of conversations to skip"),
    limit: int = Query(20, ge=1, le=100, description="Maximum conversations to return"),
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """List all conversations for the user.

    Args:
        skip: Pagination offset
        limit: Maximum number of results
        db: Database session
        user_id: Current user ID

    Returns:
        List of conversations
    """
    chat_service = get_chat_service(db)
    conversations, total = chat_service.get_user_conversations(user_id, skip, limit)

    return [
        ConversationListResponse(
            id=conv.id,
            title=conv.title,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
            message_count=len(conv.messages) if hasattr(conv, 'messages') else 0
        )
        for conv in conversations
    ]


@router.get(
    "/{conversation_id}",
    response_model=ConversationDetailResponse,
    summary="Get conversation details",
    description="Retrieves a conversation with all its messages."
)
async def get_conversation(
    conversation_id: int,
    skip: int = Query(0, ge=0, description="Number of messages to skip"),
    limit: int = Query(50, ge=1, le=100, description="Maximum messages to return"),
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """Get conversation details with messages.

    Args:
        conversation_id: Conversation ID
        skip: Pagination offset for messages
        limit: Maximum messages to return
        db: Database session
        user_id: Current user ID

    Returns:
        Conversation details with messages
    """
    chat_service = get_chat_service(db)
    conversation = chat_service.get_conversation_detail(
        conversation_id, user_id, skip, limit
    )

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation {conversation_id} not found"
        )

    return conversation


@router.patch(
    "/{conversation_id}",
    response_model=ConversationListResponse,
    summary="Update conversation",
    description="Updates a conversation (e.g., title)."
)
async def update_conversation(
    conversation_id: int,
    update_data: ConversationUpdate,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """Update conversation details.

    Args:
        conversation_id: Conversation ID
        update_data: Update data
        db: Database session
        user_id: Current user ID

    Returns:
        Updated conversation details
    """
    chat_service = get_chat_service(db)
    conversation = chat_service.update_conversation(
        conversation_id, user_id, update_data
    )

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation {conversation_id} not found"
        )

    return ConversationListResponse(
        id=conversation.id,
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        message_count=len(conversation.messages) if hasattr(conversation, 'messages') else 0
    )


@router.delete(
    "/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete conversation",
    description="Deletes a conversation and all its messages."
)
async def delete_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """Delete a conversation.

    Args:
        conversation_id: Conversation ID
        db: Database session
        user_id: Current user ID

    Returns:
        No content
    """
    chat_service = get_chat_service(db)
    deleted = chat_service.delete_conversation(conversation_id, user_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conversation {conversation_id} not found"
        )

    logger.info(f"Deleted conversation {conversation_id}")


@router.get(
    "/{conversation_id}/messages",
    response_model=List[MessageResponse],
    summary="Get conversation messages",
    description="Retrieves messages from a conversation."
)
async def get_messages(
    conversation_id: int,
    limit: int = Query(10, ge=1, le=100, description="Maximum messages to return"),
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """Get messages from a conversation.

    Args:
        conversation_id: Conversation ID
        limit: Maximum messages to return
        db: Database session
        user_id: Current user ID

    Returns:
        List of messages
    """
    chat_service = get_chat_service(db)
    messages = chat_service.get_conversation_messages(
        conversation_id, user_id, limit
    )

    # Check if conversation exists
    if not messages:
        # Verify conversation exists
        from app.models import Conversation
        conversation = (
            db.query(Conversation)
            .filter(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
            .first()
        )

        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Conversation {conversation_id} not found"
            )

    return messages


@router.post(
    "/chat",
    response_model=ChatResponse,
    summary="Send a chat message",
    description="Sends a message to start a new chat or continue an existing conversation."
)
async def send_chat_message(
    chat_request: ChatRequest,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """Send a message and get AI response.

    Args:
        chat_request: Chat request with message
        db: Database session
        user_id: Current user ID

    Returns:
        Chat response with assistant message
    """
    chat_service = get_chat_service(db)

    try:
        response = chat_service.send_message(user_id, chat_request)
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post(
    "/{conversation_id}/messages",
    response_model=ChatResponse,
    summary="Send message to existing conversation",
    description="Sends a message to an existing conversation."
)
async def send_message_to_conversation(
    conversation_id: int,
    chat_request: ChatRequest,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
):
    """Send a message to an existing conversation.

    Args:
        conversation_id: Conversation ID
        chat_request: Chat request with message
        db: Database session
        user_id: Current user ID

    Returns:
        Chat response with assistant message
    """
    chat_request.conversation_id = conversation_id

    chat_service = get_chat_service(db)

    try:
        response = chat_service.send_message(user_id, chat_request)
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
