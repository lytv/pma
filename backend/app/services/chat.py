"""Chat service for managing conversations and messages."""
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models import Conversation, Message
from app.schemas import (
    ConversationCreate,
    ConversationUpdate,
    ChatRequest,
    ChatResponse,
    MessageCreate,
    MessageResponse,
    ConversationDetailResponse,
    ConversationListResponse,
)
from app.core.logging import logger


class ChatService:
    """Service class for chat operations."""

    def __init__(self, db: Session):
        """Initialize chat service with database session."""
        self.db = db

    def create_conversation(
        self,
        user_id: int,
        conversation_data: ConversationCreate
    ) -> Conversation:
        """Create a new conversation for a user.

        Args:
            user_id: ID of the user creating the conversation
            conversation_data: Conversation creation data

        Returns:
            Created Conversation object
        """
        conversation = Conversation(
            user_id=user_id,
            title=conversation_data.title or f"Chat {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}"
        )
        self.db.add(conversation)
        self.db.commit()
        self.db.refresh(conversation)

        logger.info(f"Created conversation {conversation.id} for user {user_id}")
        return conversation

    def get_user_conversations(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[Conversation], int]:
        """Get paginated list of user's conversations.

        Args:
            user_id: ID of the user
            skip: Number of conversations to skip
            limit: Maximum number of conversations to return

        Returns:
            Tuple of (conversations list, total count)
        """
        # Get total count
        total = self.db.query(Conversation).filter(
            Conversation.user_id == user_id
        ).count()

        # Get conversations with message count
        conversations = (
            self.db.query(Conversation)
            .filter(Conversation.user_id == user_id)
            .order_by(desc(Conversation.updated_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

        return conversations, total

    def get_conversation_detail(
        self,
        conversation_id: int,
        user_id: int,
        skip: int = 0,
        limit: int = 50
    ) -> Optional[ConversationDetailResponse]:
        """Get conversation details with messages.

        Args:
            conversation_id: ID of the conversation
            user_id: ID of the user (for authorization)
            skip: Number of messages to skip
            limit: Maximum number of messages to return

        Returns:
            ConversationDetailResponse or None if not found
        """
        conversation = (
            self.db.query(Conversation)
            .filter(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
            .first()
        )

        if not conversation:
            return None

        # Get messages with pagination
        messages = (
            self.db.query(Message)
            .filter(Message.conversation_id == conversation_id)
            .order_by(Message.created_at)
            .offset(skip)
            .limit(limit)
            .all()
        )

        return ConversationDetailResponse(
            id=conversation.id,
            title=conversation.title,
            user_id=conversation.user_id,
            created_at=conversation.created_at,
            updated_at=conversation.updated_at,
            messages=[
                MessageResponse(
                    id=msg.id,
                    conversation_id=msg.conversation_id,
                    role=msg.role,
                    content=msg.content,
                    created_at=msg.created_at
                )
                for msg in messages
            ]
        )

    def update_conversation(
        self,
        conversation_id: int,
        user_id: int,
        update_data: ConversationUpdate
    ) -> Optional[Conversation]:
        """Update conversation title.

        Args:
            conversation_id: ID of the conversation
            user_id: ID of the user (for authorization)
            update_data: Update data

        Returns:
            Updated Conversation or None if not found
        """
        conversation = (
            self.db.query(Conversation)
            .filter(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
            .first()
        )

        if not conversation:
            return None

        if update_data.title is not None:
            conversation.title = update_data.title

        self.db.commit()
        self.db.refresh(conversation)

        logger.info(f"Updated conversation {conversation_id}")
        return conversation

    def delete_conversation(self, conversation_id: int, user_id: int) -> bool:
        """Delete a conversation.

        Args:
            conversation_id: ID of the conversation
            user_id: ID of the user (for authorization)

        Returns:
            True if deleted, False if not found
        """
        conversation = (
            self.db.query(Conversation)
            .filter(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
            .first()
        )

        if not conversation:
            return False

        self.db.delete(conversation)
        self.db.commit()

        logger.info(f"Deleted conversation {conversation_id}")
        return True

    def get_conversation_messages(
        self,
        conversation_id: int,
        user_id: int,
        limit: int = 10
    ) -> List[MessageResponse]:
        """Get recent messages from a conversation.

        Args:
            conversation_id: ID of the conversation
            user_id: ID of the user (for authorization)
            limit: Maximum number of messages to return

        Returns:
            List of MessageResponse objects
        """
        # Verify conversation belongs to user
        conversation = (
            self.db.query(Conversation)
            .filter(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
            .first()
        )

        if not conversation:
            return []

        messages = (
            self.db.query(Message)
            .filter(Message.conversation_id == conversation_id)
            .order_by(desc(Message.created_at))
            .limit(limit)
            .all()
        )

        # Reverse to get chronological order
        messages.reverse()

        return [
            MessageResponse(
                id=msg.id,
                conversation_id=msg.conversation_id,
                role=msg.role,
                content=msg.content,
                created_at=msg.created_at
            )
            for msg in messages
        ]

    def send_message(
        self,
        user_id: int,
        chat_request: ChatRequest
    ) -> ChatResponse:
        """Send a message and get AI response.

        Args:
            user_id: ID of the user
            chat_request: Chat request data

        Returns:
            ChatResponse with the assistant's response
        """
        # Get or create conversation
        if chat_request.conversation_id:
            conversation = (
                self.db.query(Conversation)
                .filter(
                    Conversation.id == chat_request.conversation_id,
                    Conversation.user_id == user_id
                )
                .first()
            )

            if not conversation:
                raise ValueError(f"Conversation {chat_request.conversation_id} not found")
        else:
            # Create new conversation
            conversation = self.create_conversation(
                user_id=user_id,
                conversation_data=ConversationCreate(title=None)
            )

        # Save user message
        user_message = Message(
            conversation_id=conversation.id,
            role="user",
            content=chat_request.message
        )
        self.db.add(user_message)
        self.db.commit()
        self.db.refresh(user_message)

        # Get conversation context
        context_messages = self.get_conversation_messages(
            conversation_id=conversation.id,
            user_id=user_id,
            limit=10
        )

        # Get AI response (placeholder for now - would integrate with LLM service)
        response_content = self._generate_response(
            user_message=chat_request.message,
            context_messages=context_messages,
            context_enabled=chat_request.context_enabled
        )

        # Save assistant message
        assistant_message = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=response_content
        )
        self.db.add(assistant_message)
        self.db.commit()
        self.db.refresh(assistant_message)

        # Update conversation timestamp
        conversation.updated_at = datetime.utcnow()
        self.db.commit()

        logger.info(f"Message sent in conversation {conversation.id}")

        return ChatResponse(
            conversation_id=conversation.id,
            message_id=assistant_message.id,
            response=response_content,
            message=MessageResponse(
                id=assistant_message.id,
                conversation_id=assistant_message.conversation_id,
                role=assistant_message.role,
                content=assistant_message.content,
                created_at=assistant_message.created_at
            )
        )

    def _generate_response(
        self,
        user_message: str,
        context_messages: List[MessageResponse],
        context_enabled: bool = True
    ) -> str:
        """Generate AI response (placeholder implementation).

        This is a placeholder that would be replaced with actual LLM integration.
        For now, it returns a simple echo response.

        Args:
            user_message: The user's message
            context_messages: Previous messages in the conversation
            context_enabled: Whether to use RAG context

        Returns:
            Generated response string
        """
        # Placeholder response - in production, this would call an LLM
        response = f"I received your message: '{user_message}'\n\n"

        if context_enabled and context_messages:
            response += f"(Considering {len(context_messages)} previous messages for context)\n"

        response += "\nThis is a placeholder response. In production, this would be generated by an AI model."

        return response


def get_chat_service(db: Session) -> ChatService:
    """Dependency function to get chat service.

    Args:
        db: Database session

    Returns:
        ChatService instance
    """
    return ChatService(db)
