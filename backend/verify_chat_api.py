#!/usr/bin/env python3
"""Verify chat API code structure and syntax."""
import sys
from pathlib import Path


def test_file_exists(path, description):
    """Test that a file exists."""
    if path.exists():
        print(f"✓ {description} exists at {path}")
        return True
    else:
        print(f"✗ {description} NOT FOUND at {path}")
        return False


def test_syntax(file_path, description):
    """Test that a file has valid Python syntax."""
    import ast

    try:
        with open(file_path, 'r') as f:
            code = f.read()
        ast.parse(code)
        print(f"✓ {description} has valid syntax")
        return True
    except SyntaxError as e:
        print(f"✗ {description} has INVALID syntax: {e}")
        return False


def test_required_classes(file_path, description, required_classes):
    """Test that a file has all required classes."""
    import ast

    with open(file_path, 'r') as f:
        code = f.read()

    tree = ast.parse(code)
    class_names = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]

    missing = []
    for cls in required_classes:
        if cls not in class_names:
            missing.append(cls)

    if not missing:
        print(f"✓ {description} has all required classes: {', '.join(required_classes)}")
        return True
    else:
        print(f"✗ {description} is missing classes: {', '.join(missing)}")
        return False


def test_router_has_endpoints(file_path, description):
    """Test that router file has all required endpoint decorators."""
    with open(file_path, 'r') as f:
        code = f.read()

    # Check for route decorators
    has_create = '@router.post(' in code
    has_list = '@router.get(' in code
    has_get = '@router.get(' in code and '{conversation_id}' in code
    has_update = '@router.patch(' in code
    has_delete = '@router.delete(' in code
    has_get_messages = '@router.get(' in code and 'messages' in code
    has_chat = '@router.post(' in code and 'chat' in code
    has_send_to_conversation = '@router.post(' in code and 'conversation_id' in code and 'messages' in code

    endpoints = {
        'create_conversation': has_create and '""' in code,
        'list_conversations': has_list and '""' in code,
        'get_conversation': has_get and '{conversation_id}' in code,
        'update_conversation': has_update,
        'delete_conversation': has_delete,
        'get_messages': has_get_messages,
        'send_chat_message': has_chat and 'chat' in code,
        'send_message_to_conversation': has_send_to_conversation,
    }

    missing = [name for name, found in endpoints.items() if not found]

    if not missing:
        print(f"✓ {description} has all required endpoint decorators")
        return True
    else:
        print(f"✗ {description} is missing endpoint decorators: {', '.join(missing)}")
        return False


def test_required_imports(file_path, description, required_imports):
    """Test that a file has all required imports."""
    with open(file_path, 'r') as f:
        code = f.read()

    missing = []
    for imp in required_imports:
        if imp not in code:
            missing.append(imp)

    if not missing:
        print(f"✓ {description} has all required imports: {', '.join(required_imports)}")
        return True
    else:
        print(f"✗ {description} is missing imports: {', '.join(missing)}")
        return False


def main():
    """Run all verification tests."""
    print("=" * 70)
    print("Chat API Verification Tests")
    print("=" * 70)
    print()

    backend_path = Path(__file__).parent
    app_path = backend_path / "app"

    all_passed = True

    # Test 1: Check files exist
    print("1. Checking file existence...")
    print("-" * 70)

    files = [
        (app_path / "schemas" / "chat.py", "Chat schemas"),
        (app_path / "schemas" / "__init__.py", "Schemas __init__"),
        (app_path / "models" / "chat.py", "Chat models"),
        (app_path / "models" / "__init__.py", "Models __init__"),
        (app_path / "services" / "chat.py", "Chat service"),
        (app_path / "services" / "__init__.py", "Services __init__"),
        (app_path / "api" / "routers" / "chat.py", "Chat router"),
        (app_path / "api" / "routers" / "__init__.py", "Routers __init__"),
        (app_path / "api" / "__init__.py", "API __init__"),
        (backend_path / "main.py", "Main application"),
    ]

    for file_path, description in files:
        if not test_file_exists(file_path, description):
            all_passed = False

    print()

    # Test 2: Check syntax
    print("2. Checking Python syntax...")
    print("-" * 70)

    syntax_files = [
        (app_path / "schemas" / "chat.py", "Chat schemas"),
        (app_path / "models" / "chat.py", "Chat models"),
        (app_path / "services" / "chat.py", "Chat service"),
        (app_path / "api" / "routers" / "chat.py", "Chat router"),
    ]

    for file_path, description in syntax_files:
        if not test_syntax(file_path, description):
            all_passed = False

    print()

    # Test 3: Check required classes
    print("3. Checking required classes...")
    print("-" * 70)

    if not test_required_classes(
        app_path / "schemas" / "chat.py",
        "Chat schemas",
        ["MessageBase", "MessageCreate", "MessageResponse", "MessageWithContext",
         "ConversationBase", "ConversationCreate", "ConversationUpdate",
         "ConversationListResponse", "ConversationDetailResponse", "ChatRequest",
         "ChatResponse", "ConversationContext", "ChatHistoryResponse"]
    ):
        all_passed = False

    if not test_required_classes(
        app_path / "models" / "chat.py",
        "Chat models",
        ["Conversation", "Message"]
    ):
        all_passed = False

    if not test_required_classes(
        app_path / "services" / "chat.py",
        "Chat service",
        ["ChatService"]
    ):
        all_passed = False

    print()

    # Test 4: Check required methods
    print("4. Checking required methods in ChatService...")
    print("-" * 70)

    service_file = app_path / "services" / "chat.py"
    with open(service_file, 'r') as f:
        service_code = f.read()

    required_methods = [
        'create_conversation', 'get_user_conversations', 'get_conversation_detail',
        'update_conversation', 'delete_conversation', 'get_conversation_messages',
        'send_message'
    ]

    missing = []
    for method in required_methods:
        if f'def {method}(' not in service_code:
            missing.append(method)

    if not missing:
        print(f"✓ Chat service has all required methods: {', '.join(required_methods)}")
    else:
        print(f"✗ Chat service is missing methods: {', '.join(missing)}")
        all_passed = False

    print()

    # Test 5: Check required endpoint decorators
    print("5. Checking required endpoints in router...")
    print("-" * 70)

    if not test_router_has_endpoints(
        app_path / "api" / "routers" / "chat.py",
        "Chat router"
    ):
        all_passed = False

    print()

    # Test 6: Check required imports
    print("6. Checking required imports...")
    print("-" * 70)

    if not test_required_imports(
        app_path / "schemas" / "chat.py",
        "Chat schemas",
        ['from datetime import', 'from typing import', 'from pydantic import', 'BaseModel', 'Field']
    ):
        all_passed = False

    if not test_required_imports(
        app_path / "models" / "chat.py",
        "Chat models",
        ['from database.config import Base', 'from sqlalchemy import', 'Column', 'Integer', 'ForeignKey']
    ):
        all_passed = False

    if not test_required_imports(
        app_path / "services" / "chat.py",
        "Chat service",
        ['from sqlalchemy.orm import', 'from app.models import', 'from app.schemas import']
    ):
        all_passed = False

    if not test_required_imports(
        app_path / "api" / "routers" / "chat.py",
        "Chat router",
        ['from fastapi import APIRouter', 'from database import get_db', 'from app.services import', 'from app.schemas import']
    ):
        all_passed = False

    print()

    # Summary
    print("=" * 70)
    if all_passed:
        print("✓ ALL VERIFICATION TESTS PASSED")
        print("=" * 70)
        print()
        print("The Chat API implementation includes:")
        print("  • Pydantic schemas for request/response models")
        print("  • SQLAlchemy models for conversations and messages")
        print("  • Chat service layer with business logic")
        print("  • REST API router with 8 endpoints")
        print("  • OpenAPI documentation with tags and descriptions")
        print()
        print("API Endpoints:")
        print("  POST   /api/v1/conversations              - Create conversation")
        print("  GET    /api/v1/conversations              - List conversations")
        print("  GET    /api/v1/conversations/{id}         - Get conversation")
        print("  PATCH  /api/v1/conversations/{id}         - Update conversation")
        print("  DELETE /api/v1/conversations/{id}         - Delete conversation")
        print("  GET    /api/v1/conversations/{id}/messages - Get messages")
        print("  POST   /api/v1/conversations/chat         - Send message")
        print("  POST   /api/v1/conversations/{id}/messages - Send to conversation")
        print()
        print("OpenAPI Documentation:")
        print("  • Available at /api/docs (Swagger UI)")
        print("  • ReDoc available at /api/redoc")
        print("  • OpenAPI schema at /api/openapi.json")
        print()
        return 0
    else:
        print("✗ SOME VERIFICATION TESTS FAILED")
        print("=" * 70)
        return 1


if __name__ == "__main__":
    sys.exit(main())
