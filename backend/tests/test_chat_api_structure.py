"""Test chat API code structure and imports."""
import pytest
import sys
from pathlib import Path


def test_chat_schemas_import():
    """Test that chat schemas can be imported successfully."""
    try:
        from app.schemas import (
            MessageBase,
            MessageCreate,
            MessageResponse,
            MessageWithContext,
            ConversationBase,
            ConversationCreate,
            ConversationUpdate,
            ConversationListResponse,
            ConversationDetailResponse,
            ChatRequest,
            ChatResponse,
            ConversationContext,
            ChatHistoryResponse,
        )
        # Verify schemas have required attributes
        assert hasattr(MessageBase, 'model_fields')
        assert hasattr(MessageCreate, 'model_fields')
        assert hasattr(ChatRequest, 'model_fields')
        assert hasattr(ChatResponse, 'model_fields')
    except ImportError as e:
        pytest.fail(f"Failed to import chat schemas: {e}")


def test_chat_models_import():
    """Test that chat models can be imported successfully."""
    try:
        from app.models import Conversation, Message
        assert Conversation is not None
        assert Message is not None
        # Verify models have required attributes
        assert hasattr(Conversation, '__tablename__')
        assert hasattr(Message, '__tablename__')
    except ImportError as e:
        pytest.fail(f"Failed to import chat models: {e}")


def test_chat_service_import():
    """Test that chat service can be imported successfully."""
    try:
        from app.services import ChatService, get_chat_service
        assert ChatService is not None
        assert get_chat_service is not None
    except ImportError as e:
        pytest.fail(f"Failed to import chat service: {e}")


def test_chat_router_import():
    """Test that chat router can be imported successfully."""
    try:
        from app.api.routers import chat_router
        assert chat_router is not None
        assert hasattr(chat_router, 'routes')
    except ImportError as e:
        pytest.fail(f"Failed to import chat router: {e}")


def test_chat_router_has_endpoints():
    """Test that chat router has the expected endpoints."""
    from app.api.routers.chat import router

    # Get all route paths
    route_paths = [route.path for route in router.routes]

    # Check for expected endpoints
    assert '' in route_paths, "Missing create conversation endpoint"
    assert '/' in route_paths, "Missing list conversations endpoint"
    assert '/{conversation_id}' in route_paths, "Missing get conversation endpoint"
    assert '/{conversation_id}' in route_paths, "Missing update conversation endpoint"
    assert '/{conversation_id}' in route_paths, "Missing delete conversation endpoint"
    assert '/{conversation_id}/messages' in route_paths, "Missing get messages endpoint"
    assert '/chat' in route_paths, "Missing send message endpoint"
    assert '/{conversation_id}/messages' in route_paths, "Missing send message to conversation endpoint"


def test_chat_service_methods():
    """Test that ChatService has all required methods."""
    from app.services.chat import ChatService

    # Check for required methods
    assert hasattr(ChatService, 'create_conversation')
    assert hasattr(ChatService, 'get_user_conversations')
    assert hasattr(ChatService, 'get_conversation_detail')
    assert hasattr(ChatService, 'update_conversation')
    assert hasattr(ChatService, 'delete_conversation')
    assert hasattr(ChatService, 'get_conversation_messages')
    assert hasattr(ChatService, 'send_message')


def test_conversation_model_structure():
    """Test Conversation model has correct structure."""
    from app.models.chat import Conversation

    # Check required columns
    assert hasattr(Conversation, 'id')
    assert hasattr(Conversation, 'user_id')
    assert hasattr(Conversation, 'title')
    assert hasattr(Conversation, 'created_at')
    assert hasattr(Conversation, 'updated_at')

    # Check relationships
    assert hasattr(Conversation, 'messages')


def test_message_model_structure():
    """Test Message model has correct structure."""
    from app.models.chat import Message

    # Check required columns
    assert hasattr(Message, 'id')
    assert hasattr(Message, 'conversation_id')
    assert hasattr(Message, 'role')
    assert hasattr(Message, 'content')
    assert hasattr(Message, 'created_at')

    # Check relationships
    assert hasattr(Message, 'conversation')


def test_chat_request_schema():
    """Test ChatRequest schema validation."""
    from app.schemas import ChatRequest

    # Test valid request
    valid_request = ChatRequest(message="Hello, world!")
    assert valid_request.message == "Hello, world!"
    assert valid_request.conversation_id is None
    assert valid_request.context_enabled is True

    # Test with all fields
    full_request = ChatRequest(
        message="Hello",
        conversation_id=1,
        context_enabled=False,
        max_context_docs=10
    )
    assert full_request.message == "Hello"
    assert full_request.conversation_id == 1
    assert full_request.context_enabled is False
    assert full_request.max_context_docs == 10


def test_message_schemas():
    """Test message schemas."""
    from app.schemas import MessageCreate, MessageResponse

    # Test MessageCreate
    msg_create = MessageCreate(content="Test message", role="user")
    assert msg_create.content == "Test message"
    assert msg_create.role == "user"

    # Test MessageResponse
    msg_response = MessageResponse(
        id=1,
        conversation_id=1,
        role="assistant",
        content="Response",
        created_at=None  # Will be set by database
    )
    assert msg_response.id == 1
    assert msg_response.role == "assistant"


def test_conversation_schemas():
    """Test conversation schemas."""
    from app.schemas import (
        ConversationCreate,
        ConversationUpdate,
        ConversationListResponse
    )

    # Test ConversationCreate
    conv_create = ConversationCreate(title="Test Chat")
    assert conv_create.title == "Test Chat"

    # Test ConversationUpdate
    conv_update = ConversationUpdate(title="Updated Title")
    assert conv_update.title == "Updated Title"

    # Test ConversationListResponse
    conv_response = ConversationListResponse(
        id=1,
        title="Chat",
        created_at=None,
        updated_at=None,
        message_count=5
    )
    assert conv_response.id == 1
    assert conv_response.message_count == 5
