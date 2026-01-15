"""Test chat API code syntax and structure without database imports."""
import pytest
import sys
from pathlib import Path


def test_schemas_file_exists():
    """Test that chat schemas file exists."""
    schemas_path = Path(__file__).parent.parent / "app" / "schemas" / "chat.py"
    assert schemas_path.exists(), f"Chat schemas file not found at {schemas_path}"


def test_models_file_exists():
    """Test that chat models file exists."""
    models_path = Path(__file__).parent.parent / "app" / "models" / "chat.py"
    assert models_path.exists(), f"Chat models file not found at {models_path}"


def test_service_file_exists():
    """Test that chat service file exists."""
    service_path = Path(__file__).parent.parent / "app" / "services" / "chat.py"
    assert service_path.exists(), f"Chat service file not found at {service_path}"


def test_router_file_exists():
    """Test that chat router file exists."""
    router_path = Path(__file__).parent.parent / "app" / "api" / "routers" / "chat.py"
    assert router_path.exists(), f"Chat router file not found at {router_path}"


def test_schemas_syntax():
    """Test that chat schemas file has valid Python syntax."""
    import ast

    schemas_path = Path(__file__).parent.parent / "app" / "schemas" / "chat.py"
    with open(schemas_path, 'r') as f:
        code = f.read()

    try:
        ast.parse(code)
    except SyntaxError as e:
        pytest.fail(f"Invalid syntax in chat schemas: {e}")


def test_models_syntax():
    """Test that chat models file has valid Python syntax."""
    import ast

    models_path = Path(__file__).parent.parent / "app" / "models" / "chat.py"
    with open(models_path, 'r') as f:
        code = f.read()

    try:
        ast.parse(code)
    except SyntaxError as e:
        pytest.fail(f"Invalid syntax in chat models: {e}")


def test_service_syntax():
    """Test that chat service file has valid Python syntax."""
    import ast

    service_path = Path(__file__).parent.parent / "app" / "services" / "chat.py"
    with open(service_path, 'r') as f:
        code = f.read()

    try:
        ast.parse(code)
    except SyntaxError as e:
        pytest.fail(f"Invalid syntax in chat service: {e}")


def test_router_syntax():
    """Test that chat router file has valid Python syntax."""
    import ast

    router_path = Path(__file__).parent.parent / "app" / "api" / "routers" / "chat.py"
    with open(router_path, 'r') as f:
        code = f.read()

    try:
        ast.parse(code)
    except SyntaxError as e:
        pytest.fail(f"Invalid syntax in chat router: {e}")


def test_schemas_has_required_classes():
    """Test that chat schemas file has all required classes."""
    import ast

    schemas_path = Path(__file__).parent.parent / "app" / "schemas" / "chat.py"
    with open(schemas_path, 'r') as f:
        code = f.read()

    tree = ast.parse(code)
    class_names = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]

    required_classes = [
        'MessageBase',
        'MessageCreate',
        'MessageResponse',
        'MessageWithContext',
        'ConversationBase',
        'ConversationCreate',
        'ConversationUpdate',
        'ConversationListResponse',
        'ConversationDetailResponse',
        'ChatRequest',
        'ChatResponse',
        'ConversationContext',
        'ChatHistoryResponse',
    ]

    for cls in required_classes:
        assert cls in class_names, f"Missing required class: {cls}"


def test_models_has_required_classes():
    """Test that chat models file has all required classes."""
    import ast

    models_path = Path(__file__).parent.parent / "app" / "models" / "chat.py"
    with open(models_path, 'r') as f:
        code = f.read()

    tree = ast.parse(code)
    class_names = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]

    required_classes = ['Conversation', 'Message']

    for cls in required_classes:
        assert cls in class_names, f"Missing required class: {cls}"


def test_service_has_required_classes():
    """Test that chat service file has all required classes and methods."""
    import ast

    service_path = Path(__file__).parent.parent / "app" / "services" / "chat.py"
    with open(service_path, 'r') as f:
        code = f.read()

    tree = ast.parse(code)
    class_names = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
    func_names = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]

    assert 'ChatService' in class_names, "Missing ChatService class"

    required_methods = [
        'create_conversation',
        'get_user_conversations',
        'get_conversation_detail',
        'update_conversation',
        'delete_conversation',
        'get_conversation_messages',
        'send_message',
    ]

    for method in required_methods:
        assert method in func_names, f"Missing required method: {method}"


def test_router_has_required_functions():
    """Test that chat router file has all required endpoints."""
    import ast

    router_path = Path(__file__).parent.parent / "app" / "api" / "routers" / "chat.py"
    with open(router_path, 'r') as f:
        code = f.read()

    tree = ast.parse(code)
    func_names = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]

    required_endpoints = [
        'create_conversation',
        'list_conversations',
        'get_conversation',
        'update_conversation',
        'delete_conversation',
        'get_messages',
        'send_chat_message',
        'send_message_to_conversation',
    ]

    for endpoint in required_endpoints:
        assert endpoint in func_names, f"Missing required endpoint: {endpoint}"


def test_schemas_imports_pydantic():
    """Test that chat schemas file imports pydantic."""
    schemas_path = Path(__file__).parent.parent / "app" / "schemas" / "chat.py"
    with open(schemas_path, 'r') as f:
        code = f.read()

    assert 'from pydantic import' in code, "Pydantic not imported in schemas"
    assert 'BaseModel' in code, "BaseModel not used in schemas"
    assert 'Field' in code, "Field not used in schemas"


def test_schemas_has_datetime_import():
    """Test that chat schemas file imports datetime."""
    schemas_path = Path(__file__).parent.parent / "app" / "schemas" / "chat.py"
    with open(schemas_path, 'r') as f:
        code = f.read()

    assert 'from datetime import' in code, "datetime not imported in schemas"


def test_models_imports_base():
    """Test that chat models file imports Base."""
    models_path = Path(__file__).parent.parent / "app" / "models" / "chat.py"
    with open(models_path, 'r') as f:
        code = f.read()

    assert 'from database.config import Base' in code, "Base not imported in models"
    assert 'Column' in code, "Column not imported in models"
    assert 'Integer' in code, "Integer not imported in models"
    assert 'String' in code, "String not imported in models"


def test_service_imports_models():
    """Test that chat service file imports models and schemas."""
    service_path = Path(__file__).parent.parent / "app" / "services" / "chat.py"
    with open(service_path, 'r') as f:
        code = f.read()

    assert 'from app.models import' in code, "Models not imported in service"
    assert 'from app.schemas import' in code, "Schemas not imported in service"


def test_router_imports_dependencies():
    """Test that chat router file imports required dependencies."""
    router_path = Path(__file__).parent.parent / "app" / "api" / "routers" / "chat.py"
    with open(router_path, 'r') as f:
        code = f.read()

    assert 'from fastapi import APIRouter' in code or 'from fastapi import' in code, "FastAPI not imported in router"
    assert 'from database import get_db' in code or 'from database import' in code, "Database not imported in router"
    assert 'from app.services import' in code, "Services not imported in router"
    assert 'from app.schemas import' in code, "Schemas not imported in router"


def test_schemas_module_init():
    """Test that schemas module has __init__.py file."""
    init_path = Path(__file__).parent.parent / "app" / "schemas" / "__init__.py"
    assert init_path.exists(), "schemas/__init__.py not found"


def test_models_module_init():
    """Test that models module has __init__.py file."""
    init_path = Path(__file__).parent.parent / "app" / "models" / "__init__.py"
    assert init_path.exists(), "models/__init__.py not found"


def test_service_module_init():
    """Test that services module has __init__.py file."""
    init_path = Path(__file__).parent.parent / "app" / "services" / "__init__.py"
    assert init_path.exists(), "services/__init__.py not found"


def test_routers_module_init():
    """Test that routers module has __init__.py file."""
    init_path = Path(__file__).parent.parent / "app" / "api" / "routers" / "__init__.py"
    assert init_path.exists(), "routers/__init__.py not found"


def test_api_module_init():
    """Test that api module has __init__.py file."""
    init_path = Path(__file__).parent.parent / "app" / "api" / "__init__.py"
    assert init_path.exists(), "api/__init__.py not found"
