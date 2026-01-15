"""Conversation memory service using LangChain ConversationBuffer with persistent storage."""
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from langchain.memory import ConversationBufferMemory
from langchain.schema import BaseMessage, HumanMessage, AIMessage
from sqlalchemy.orm import Session
from backend.models.conversation import Conversation, ConversationMessage
from backend.app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class ConversationMemoryService:
    """Service for managing LangChain ConversationBuffer with persistent storage.

    This service provides:
    - LangChain ConversationBuffer for conversational context
    - Persistent storage to PostgreSQL database
    - Efficient loading/saving of conversation history
    - Support for multiple conversations per user
    """

    def __init__(self, db: Session, user_id: int, conversation_id: Optional[int] = None):
        """Initialize the conversation memory service.

        Args:
            db: SQLAlchemy database session
            user_id: ID of the user
            conversation_id: Optional conversation ID to load existing conversation
        """
        self.db = db
        self.user_id = user_id
        self.conversation_id = conversation_id
        self.memory = ConversationBufferMemory(
            return_messages=True,
            input_key="input",
            output_key="output"
        )

    def create_conversation(self, title: str = "New Conversation", project_id: Optional[int] = None) -> Conversation:
        """Create a new conversation.

        Args:
            title: Title for the conversation
            project_id: Optional project ID to associate with the conversation

        Returns:
            Created Conversation object
        """
        conversation = Conversation(
            user_id=self.user_id,
            project_id=project_id,
            title=title,
        )
        self.db.add(conversation)
        self.db.commit()
        self.db.refresh(conversation)
        self.conversation_id = conversation.id
        logger.info(f"Created new conversation {conversation.id} for user {self.user_id}")
        return conversation

    def load_conversation(self, conversation_id: int) -> Conversation:
        """Load an existing conversation and its messages into memory.

        Args:
            conversation_id: ID of the conversation to load

        Returns:
            Conversation object with loaded messages
        """
        conversation = self.db.query(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == self.user_id
        ).first()

        if not conversation:
            raise ValueError(f"Conversation {conversation_id} not found or access denied")

        self.conversation_id = conversation_id

        # Load messages from database into LangChain memory
        messages = self.db.query(ConversationMessage).filter(
            ConversationMessage.conversation_id == conversation_id
        ).order_by(ConversationMessage.created_at).all()

        # Convert database messages to LangChain messages
        for msg in messages:
            if msg.role == "human":
                self.memory.chat_memory.add_user_message(msg.content)
            elif msg.role == "ai":
                self.memory.chat_memory.add_ai_message(msg.content)
            elif msg.role == "system":
                # System messages are stored but not added to buffer
                pass

        logger.info(f"Loaded conversation {conversation_id} with {len(messages)} messages")
        return conversation

    def save_message(self, role: str, content: str, token_count: Optional[int] = None, metadata: Optional[Dict] = None) -> ConversationMessage:
        """Save a message to the database and optionally to memory.

        Args:
            role: Message role (human, ai, system)
            content: Message content
            token_count: Optional token count for the message
            metadata: Optional metadata dictionary

        Returns:
            Created ConversationMessage object
        """
        if not self.conversation_id:
            raise ValueError("No conversation loaded. Call create_conversation() or load_conversation() first")

        # Add to LangChain memory
        if role == "human":
            self.memory.chat_memory.add_user_message(content)
        elif role == "ai":
            self.memory.chat_memory.add_ai_message(content)
        elif role == "system":
            # System messages are not added to conversational buffer
            pass

        # Save to database
        message = ConversationMessage(
            conversation_id=self.conversation_id,
            role=role,
            content=content,
            token_count=token_count,
            metadata=metadata
        )
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)

        # Update conversation timestamp
        conversation = self.db.query(Conversation).filter(Conversation.id == self.conversation_id).first()
        if conversation:
            conversation.updated_at = datetime.utcnow()
            self.db.commit()

        return message

    def get_memory_variables(self) -> Dict[str, Any]:
        """Get the memory variables from LangChain ConversationBuffer.

        Returns:
            Dictionary containing memory variables (history, etc.)
        """
        return self.memory.load_memory_variables({})

    def get_conversation_history(self) -> List[BaseMessage]:
        """Get the full conversation history as LangChain messages.

        Returns:
            List of BaseMessage objects
        """
        return self.memory.chat_memory.messages

    def clear_memory(self) -> None:
        """Clear the in-memory conversation buffer."""
        self.memory.clear()
        logger.info(f"Cleared memory for conversation {self.conversation_id}")

    def delete_conversation(self, conversation_id: int) -> bool:
        """Delete a conversation and all its messages.

        Args:
            conversation_id: ID of the conversation to delete

        Returns:
            True if deleted successfully, False otherwise
        """
        conversation = self.db.query(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == self.user_id
        ).first()

        if not conversation:
            return False

        # Delete will cascade to messages due to relationship
        self.db.delete(conversation)
        self.db.commit()
        self.conversation_id = None
        self.clear_memory()
        logger.info(f"Deleted conversation {conversation_id}")
        return True

    def list_user_conversations(self, limit: int = 50, offset: int = 0) -> List[Conversation]:
        """List all conversations for the current user.

        Args:
            limit: Maximum number of conversations to return
            offset: Number of conversations to skip

        Returns:
            List of Conversation objects
        """
        return self.db.query(Conversation).filter(
            Conversation.user_id == self.user_id
        ).order_by(Conversation.updated_at.desc()).offset(offset).limit(limit).all()

    def get_conversation_stats(self, conversation_id: int) -> Dict[str, Any]:
        """Get statistics for a conversation.

        Args:
            conversation_id: ID of the conversation

        Returns:
            Dictionary with conversation statistics
        """
        conversation = self.db.query(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == self.user_id
        ).first()

        if not conversation:
            raise ValueError(f"Conversation {conversation_id} not found")

        message_count = self.db.query(ConversationMessage).filter(
            ConversationMessage.conversation_id == conversation_id
        ).count()

        # Calculate token usage
        total_tokens = self.db.query(
            func.sum(ConversationMessage.token_count)
        ).filter(
            ConversationMessage.conversation_id == conversation_id
        ).scalar() or 0

        return {
            "conversation_id": conversation_id,
            "title": conversation.title,
            "message_count": message_count,
            "total_tokens": total_tokens,
            "created_at": conversation.created_at.isoformat(),
            "updated_at": conversation.updated_at.isoformat(),
            "is_active": conversation.is_active,
        }

    async def get_memory_for_llm(self) -> str:
        """Get formatted conversation history for LLM context.

        Returns:
            Formatted string of conversation history
        """
        messages = self.get_conversation_history()
        formatted_history = []

        for msg in messages:
            if isinstance(msg, HumanMessage):
                formatted_history.append(f"Human: {msg.content}")
            elif isinstance(msg, AIMessage):
                formatted_history.append(f"Assistant: {msg.content}")

        return "\n\n".join(formatted_history)

    def export_conversation(self, conversation_id: int) -> Dict[str, Any]:
        """Export a conversation to a dictionary format.

        Args:
            conversation_id: ID of the conversation to export

        Returns:
            Dictionary containing full conversation data
        """
        conversation = self.load_conversation(conversation_id)
        messages = self.db.query(ConversationMessage).filter(
            ConversationMessage.conversation_id == conversation_id
        ).order_by(ConversationMessage.created_at).all()

        return {
            "id": conversation.id,
            "user_id": conversation.user_id,
            "project_id": conversation.project_id,
            "title": conversation.title,
            "created_at": conversation.created_at.isoformat(),
            "updated_at": conversation.updated_at.isoformat(),
            "messages": [msg.to_dict() for msg in messages],
            "metadata": conversation.metadata,
        }
