"""Database models initialization."""
from backend.database.config import Base, engine
from .user import User
from .project import Project
from .conversation import Conversation, ConversationMessage
from .feature import Feature
from .knowledge_base_document import KnowledgeBaseDocument

# Import all models to ensure they're registered with Base
__all__ = [
    "Base",
    "engine",
    "User",
    "Project",
    "Conversation",
    "ConversationMessage",
    "Feature",
    "KnowledgeBaseDocument",
]
