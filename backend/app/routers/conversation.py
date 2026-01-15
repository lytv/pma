"""Conversation API router for managing chat conversations."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from backend.database.config import get_db
from backend.app.services.conversation_memory import ConversationMemoryService
from backend.app.schemas.chat import (
    ConversationCreate,
    ConversationUpdate,
    ConversationListResponse,
    ConversationDetailResponse,
    MessageResponse,
)
from backend.app.api.v1 import deps
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/conversations", response_model=ConversationDetailResponse, status_code=201)
def create_conversation(
    conversation_in: ConversationCreate,
    db: Session = Depends(get_db),
    current_user = Depends(deps.get_current_user),
):
    """Create a new conversation.

    Args:
        conversation_in: Conversation creation data
        db: Database session
        current_user: Authenticated user

    Returns:
        Created conversation with empty messages list
    """
    try:
        memory_service = ConversationMemoryService(db, current_user.id)
        conversation = memory_service.create_conversation(
            title=conversation_in.title or "New Conversation"
        )
        return conversation
    except Exception as e:
        logger.error(f"Error creating conversation: {e}")
        raise HTTPException(status_code=500, detail="Failed to create conversation")


@router.get("/conversations", response_model=List[ConversationListResponse])
def list_conversations(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user = Depends(deps.get_current_user),
):
    """List all conversations for the current user.

    Args:
        limit: Maximum number of conversations to return
        offset: Number of conversations to skip
        db: Database session
        current_user: Authenticated user

    Returns:
        List of conversations with basic information
    """
    try:
        memory_service = ConversationMemoryService(db, current_user.id)
        conversations = memory_service.list_user_conversations(limit=limit, offset=offset)
        return conversations
    except Exception as e:
        logger.error(f"Error listing conversations: {e}")
        raise HTTPException(status_code=500, detail="Failed to list conversations")


@router.get("/conversations/{conversation_id}", response_model=ConversationDetailResponse)
def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(deps.get_current_user),
):
    """Get a specific conversation with all its messages.

    Args:
        conversation_id: ID of the conversation to retrieve
        db: Database session
        current_user: Authenticated user

    Returns:
        Conversation with all messages
    """
    try:
        memory_service = ConversationMemoryService(db, current_user.id)
        conversation = memory_service.load_conversation(conversation_id)

        # Get all messages
        messages = db.query(ConversationMessage).filter(
            ConversationMessage.conversation_id == conversation_id
        ).order_by(ConversationMessage.created_at).all()

        return {
            **conversation.__dict__,
            "messages": messages,
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting conversation {conversation_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get conversation")


@router.put("/conversations/{conversation_id}", response_model=ConversationListResponse)
def update_conversation(
    conversation_id: int,
    conversation_in: ConversationUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(deps.get_current_user),
):
    """Update a conversation's title or metadata.

    Args:
        conversation_id: ID of the conversation to update
        conversation_in: Update data
        db: Database session
        current_user: Authenticated user

    Returns:
        Updated conversation
    """
    try:
        memory_service = ConversationMemoryService(db, current_user.id)
        conversation = memory_service.load_conversation(conversation_id)

        if conversation_in.title:
            conversation.title = conversation_in.title

        db.commit()
        db.refresh(conversation)

        return conversation
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating conversation {conversation_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to update conversation")


@router.delete("/conversations/{conversation_id}", status_code=204)
def delete_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(deps.get_current_user),
):
    """Delete a conversation and all its messages.

    Args:
        conversation_id: ID of the conversation to delete
        db: Database session
        current_user: Authenticated user

    Returns:
        No content on success
    """
    try:
        memory_service = ConversationMemoryService(db, current_user.id)
        success = memory_service.delete_conversation(conversation_id)

        if not success:
            raise HTTPException(status_code=404, detail="Conversation not found")

        return None
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting conversation {conversation_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete conversation")


@router.get("/conversations/{conversation_id}/messages", response_model=List[MessageResponse])
def get_conversation_messages(
    conversation_id: int,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user = Depends(deps.get_current_user),
):
    """Get messages for a specific conversation.

    Args:
        conversation_id: ID of the conversation
        limit: Maximum number of messages to return
        offset: Number of messages to skip
        db: Database session
        current_user: Authenticated user

    Returns:
        List of messages in the conversation
    """
    try:
        # Verify user has access to this conversation
        conversation = db.query(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == current_user.id
        ).first()

        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")

        messages = db.query(ConversationMessage).filter(
            ConversationMessage.conversation_id == conversation_id
        ).order_by(ConversationMessage.created_at).offset(offset).limit(limit).all()

        return messages
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting messages for conversation {conversation_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get messages")


@router.post("/conversations/{conversation_id}/messages", response_model=MessageResponse, status_code=201)
def create_message(
    conversation_id: int,
    role: str,
    content: str,
    db: Session = Depends(get_db),
    current_user = Depends(deps.get_current_user),
):
    """Add a message to a conversation.

    Args:
        conversation_id: ID of the conversation
        role: Message role (user, assistant, system)
        content: Message content
        db: Database session
        current_user: Authenticated user

    Returns:
        Created message
    """
    try:
        memory_service = ConversationMemoryService(db, current_user.id)
        memory_service.load_conversation(conversation_id)

        message = memory_service.save_message(role=role, content=content)
        return message
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating message in conversation {conversation_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to create message")


@router.get("/conversations/{conversation_id}/context")
def get_conversation_context(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(deps.get_current_user),
):
    """Get conversation context for LLM integration.

    Args:
        conversation_id: ID of the conversation
        db: Database session
        current_user: Authenticated user

    Returns:
        Formatted conversation context
    """
    try:
        memory_service = ConversationMemoryService(db, current_user.id)
        memory_service.load_conversation(conversation_id)

        context = memory_service.get_memory_for_llm()
        memory_vars = memory_service.get_memory_variables()

        return {
            "conversation_id": conversation_id,
            "formatted_context": context,
            "memory_variables": memory_vars,
            "message_count": len(memory_service.get_conversation_history()),
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting context for conversation {conversation_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get context")


@router.get("/conversations/{conversation_id}/export")
def export_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(deps.get_current_user),
):
    """Export a conversation to JSON format.

    Args:
        conversation_id: ID of the conversation to export
        db: Database session
        current_user: Authenticated user

    Returns:
        Full conversation data in JSON format
    """
    try:
        memory_service = ConversationMemoryService(db, current_user.id)
        conversation_data = memory_service.export_conversation(conversation_id)
        return conversation_data
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error exporting conversation {conversation_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to export conversation")
