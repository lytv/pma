"""Document ingestion service for PM documents with chunking and embedding generation."""
import asyncio
import hashlib
import re
import time
import uuid
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

from langchain.text_splitter import (
    CharacterTextSplitter,
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
    SentenceTransformersTokenTextSplitter,
)
from loguru import logger

from services.embedding_service import (
    EmbeddingService,
    get_embedding_service,
)
from services.vector_db_service import (
    VectorDatabaseService,
    get_vector_db_service,
)
from vector_db.models import (
    Document,
    DocumentCreate,
)


class ChunkingStrategy(str, Enum):
    """Document chunking strategies."""
    PARAGRAPH = "paragraph"
    SENTENCE = "sentence"
    RECURSIVE = "recursive"
    MARKDOWN = "markdown"
    TOKEN_BASED = "token_based"


class DocumentSource(str, Enum):
    """Source types for documents."""
    TEXT = "text"
    MARKDOWN = "markdown"
    FILE = "file"
    API = "api"


@dataclass
class ChunkingConfig:
    """Configuration for document chunking."""
    strategy: ChunkingStrategy = ChunkingStrategy.RECURSIVE
    chunk_size: int = 1000
    chunk_overlap: int = 200
    separators: list[str] | None = None
    keep_separators: bool = False
    is_separator_regex: bool = False

    # For token-based splitting
    tokens_per_chunk: int = 256

    # For markdown-specific splitting
    headers_to_split_on: list[tuple[str, str]] | None = None


@dataclass
class SourceDocument:
    """Represents a source document for ingestion."""
    id: str
    title: str
    content: str
    source_type: DocumentSource
    metadata: dict[str, Any]
    created_at: datetime

    @classmethod
    def create(
        cls,
        title: str,
        content: str,
        source_type: DocumentSource = DocumentSource.TEXT,
        metadata: dict[str, Any] | None = None
    ) -> "SourceDocument":
        """Create a new source document."""
        doc_id = str(uuid.uuid4())
        return cls(
            id=doc_id,
            title=title,
            content=content,
            source_type=source_type,
            metadata=metadata or {},
            created_at=datetime.utcnow()
        )


@dataclass
class DocumentChunk:
    """Represents a chunk of a document."""
    id: str
    document_id: str
    chunk_index: int
    content: str
    metadata: dict[str, Any]
    token_count: int
    char_count: int

    @classmethod
    def create(
        cls,
        document_id: str,
        chunk_index: int,
        content: str,
        metadata: dict[str, Any] | None = None
    ) -> "DocumentChunk":
        """Create a new document chunk."""
        chunk_id = str(uuid.uuid4())
        token_count = len(content.split())  # Rough estimate
        char_count = len(content)

        chunk_metadata = metadata.copy() if metadata else {}
        chunk_metadata.update({
            "chunk_id": chunk_id,
            "document_id": document_id,
            "chunk_index": chunk_index,
            "token_count": token_count,
            "char_count": char_count
        })

        return cls(
            id=chunk_id,
            document_id=document_id,
            chunk_index=chunk_index,
            content=content,
            metadata=chunk_metadata,
            token_count=token_count,
            char_count=char_count
        )


@dataclass
class IngestionResult:
    """Result of document ingestion."""
    document_id: str
    title: str
    source_type: DocumentSource
    total_chunks: int
    total_characters: int
    total_tokens: int
    processing_time_ms: float
    chunk_ids: list[str]
    status: str
    error_message: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "document_id": self.document_id,
            "title": self.title,
            "source_type": self.source_type.value,
            "total_chunks": self.total_chunks,
            "total_characters": self.total_characters,
            "total_tokens": self.total_tokens,
            "processing_time_ms": self.processing_time_ms,
            "chunk_ids": self.chunk_ids,
            "status": self.status,
            "error_message": self.error_message
        }


class DocumentIngestionService:
    """Service for ingesting PM documents into the vector database."""

    def __init__(
        self,
        embedding_service: EmbeddingService | None = None,
        vector_db_service: VectorDatabaseService | None = None
    ):
        """Initialize the document ingestion service.

        Args:
            embedding_service: Embedding service instance
            vector_db_service: Vector database service instance
        """
        self.embedding_service = embedding_service or get_embedding_service()
        self.vector_db_service = vector_db_service or get_vector_db_service()
        self._text_splitters: dict[str, Any] = {}

        logger.info("Document ingestion service initialized")

    def _get_text_splitter(self, config: ChunkingConfig) -> Any:
        """Get a text splitter based on configuration.

        Args:
            config: Chunking configuration

        Returns:
            Text splitter instance
        """
        key = f"{config.strategy.value}_{config.chunk_size}_{config.chunk_overlap}"

        if key in self._text_splitters:
            return self._text_splitters[key]

        splitter: Any

        if config.strategy == ChunkingStrategy.PARAGRAPH:
            splitter = CharacterTextSplitter(
                separator="\n\n",
                chunk_size=config.chunk_size,
                chunk_overlap=config.chunk_overlap,
                keep_separator=config.keep_separators
            )
        elif config.strategy == ChunkingStrategy.SENTENCE:
            splitter = CharacterTextSplitter(
                separator=".",
                chunk_size=config.chunk_size,
                chunk_overlap=config.chunk_overlap,
                keep_separator=config.keep_separators
            )
        elif config.strategy == ChunkingStrategy.RECURSIVE:
            separators = config.separators or ["\n\n", "\n", ". ", " ", ""]
            splitter = RecursiveCharacterTextSplitter(
                separators=separators,
                chunk_size=config.chunk_size,
                chunk_overlap=config.chunk_overlap,
                keep_separator=config.keep_separators,
                is_separator_regex=config.is_separator_regex
            )
        elif config.strategy == ChunkingStrategy.MARKDOWN:
            headers = config.headers_to_split_on or [
                ("#", "Header 1"),
                ("##", "Header 2"),
                ("###", "Header 3"),
                ("####", "Header 4"),
            ]
            splitter = MarkdownHeaderTextSplitter(
                headers_to_split_on=headers
            )
            # Apply recursive splitting to each markdown section
            if config.chunk_size < 4000:  # If not already large
                self._text_splitters[key] = splitter
                # Return a combined splitter
                return self._get_text_splitter(
                    ChunkingConfig(
                        strategy=ChunkingStrategy.RECURSIVE,
                        chunk_size=config.chunk_size,
                        chunk_overlap=config.chunk_overlap
                    )
                )
        elif config.strategy == ChunkingStrategy.TOKEN_BASED:
            splitter = SentenceTransformersTokenTextSplitter(
                tokens_per_chunk=config.tokens_per_chunk,
                chunk_overlap=config.chunk_overlap
            )
        else:
            # Default to recursive
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=config.chunk_size,
                chunk_overlap=config.chunk_overlap
            )

        self._text_splitters[key] = splitter
        return splitter

    def _clean_content(self, content: str) -> str:
        """Clean and normalize content.

        Args:
            content: Raw content to clean

        Returns:
            Cleaned content
        """
        # Remove excessive whitespace
        content = re.sub(r'\n{3,}', '\n\n', content)
        content = re.sub(r' {2,}', ' ', content)

        # Remove control characters
        content = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', content)

        # Strip leading/trailing whitespace
        content = content.strip()

        return content

    def _split_document(
        self,
        document: SourceDocument,
        config: ChunkingConfig
    ) -> list[DocumentChunk]:
        """Split a document into chunks.

        Args:
            document: Source document to split
            config: Chunking configuration

        Returns:
            List of document chunks
        """
        # Clean content
        content = self._clean_content(document.content)

        # Get appropriate splitter
        splitter = self._get_text_splitter(config)

        # Split based on strategy
        if config.strategy == ChunkingStrategy.MARKDOWN:
            # For markdown, split by headers first
            md_splitter = MarkdownHeaderTextSplitter(
                headers_to_split_on=config.headers_to_split_on or [
                    ("#", "Header 1"),
                    ("##", "Header 2"),
                    ("###", "Header 3"),
                ]
            )
            md_chunks = md_splitter.split_text(content)

            # Then apply recursive splitting to each markdown section
            recursive_splitter = self._get_text_splitter(
                ChunkingStrategy.RECURSIVE,
                config.chunk_size,
                config.chunk_overlap
            )

            chunks = []
            for i, md_chunk in enumerate(md_chunks):
                # Add chunk metadata
                chunk_content = md_chunk.page_content

                # If chunk is too large, split further
                if len(chunk_content) > config.chunk_size * 1.5:
                    sub_chunks = recursive_splitter.split_text(chunk_content)
                    for j, sub_chunk in enumerate(sub_chunks):
                        chunks.append(
                            DocumentChunk.create(
                                document.id,
                                len(chunks),
                                sub_chunk,
                                {
                                    **document.metadata,
                                    "source_title": document.title,
                                    "source_type": document.source_type.value,
                                    "markdown_section": md_chunk.metadata.get("Header 1", "") or
                                                       md_chunk.metadata.get("Header 2", "") or
                                                       md_chunk.metadata.get("Header 3", ""),
                                    "chunk_type": "markdown_subchunk",
                                    "parent_chunk_index": i
                                }
                            )
                        )
                else:
                    chunks.append(
                        DocumentChunk.create(
                            document.id,
                            len(chunks),
                            chunk_content,
                            {
                                **document.metadata,
                                "source_title": document.title,
                                "source_type": document.source_type.value,
                                "markdown_section": md_chunk.metadata.get("Header 1", "") or
                                                   md_chunk.metadata.get("Header 2", "") or
                                                   md_chunk.metadata.get("Header 3", ""),
                                "chunk_type": "markdown_chunk"
                            }
                        )
                    )
        else:
            # Use standard splitting
            split_texts = splitter.split_text(content)

            chunks = []
            for i, chunk_content in enumerate(split_texts):
                chunks.append(
                    DocumentChunk.create(
                        document.id,
                        i,
                        chunk_content,
                        {
                            **document.metadata,
                            "source_title": document.title,
                            "source_type": document.source_type.value,
                            "chunk_type": "text_chunk"
                        }
                    )
                )

        logger.info(
            f"Split document '{document.title}' into {len(chunks)} chunks "
            f"using {config.strategy.value} strategy"
        )

        return chunks

    async def ingest_document(
        self,
        title: str,
        content: str,
        source_type: DocumentSource = DocumentSource.TEXT,
        metadata: dict[str, Any] | None = None,
        chunking_config: ChunkingConfig | None = None
    ) -> IngestionResult:
        """Ingest a single document into the vector database.

        Args:
            title: Document title
            content: Document content
            source_type: Source type of the document
            metadata: Additional metadata
            chunking_config: Chunking configuration

        Returns:
            IngestionResult with ingestion status
        """
        start_time = time.time()
        chunking_config = chunking_config or ChunkingConfig()

        try:
            # Create source document
            document = SourceDocument.create(
                title=title,
                content=content,
                source_type=source_type,
                metadata=metadata
            )

            logger.info(f"Ingesting document: {title}")

            # Split into chunks
            chunks = self._split_document(document, chunking_config)

            if not chunks:
                return IngestionResult(
                    document_id=document.id,
                    title=title,
                    source_type=source_type,
                    total_chunks=0,
                    total_characters=len(content),
                    total_tokens=len(content.split()),
                    processing_time_ms=(time.time() - start_time) * 1000,
                    chunk_ids=[],
                    status="warning",
                    error_message="No chunks generated from document"
                )

            # Prepare documents for vector DB
            doc_creates = []
            for chunk in chunks:
                # Create metadata for vector store
                vector_metadata = {
                    **chunk.metadata,
                    "ingested_at": datetime.utcnow().isoformat(),
                    "source_document_id": document.id,
                    "chunk_char_count": chunk.char_count,
                    "chunk_token_count": chunk.token_count
                }

                doc_create = DocumentCreate(
                    content=chunk.content,
                    metadata=vector_metadata
                )
                doc_creates.append(doc_create)

            # Add to vector database
            result = await self.vector_db_service.add_documents(
                documents=doc_creates,
                batch_size=50
            )

            # Extract chunk IDs from result
            chunk_ids = result.get("document_ids", [])

            processing_time = (time.time() - start_time) * 1000
            total_tokens = sum(chunk.token_count for chunk in chunks)

            return IngestionResult(
                document_id=document.id,
                title=title,
                source_type=source_type,
                total_chunks=len(chunks),
                total_characters=sum(chunk.char_count for chunk in chunks),
                total_tokens=total_tokens,
                processing_time_ms=processing_time,
                chunk_ids=chunk_ids,
                status="success",
                error_message=None
            )

        except Exception as e:
            logger.error(f"Failed to ingest document '{title}': {e}")
            return IngestionResult(
                document_id="",
                title=title,
                source_type=source_type,
                total_chunks=0,
                total_characters=len(content),
                total_tokens=len(content.split()),
                processing_time_ms=(time.time() - start_time) * 1000,
                chunk_ids=[],
                status="error",
                error_message=str(e)
            )

    async def ingest_documents_batch(
        self,
        documents: list[dict[str, Any]],
        chunking_config: ChunkingConfig | None = None,
        parallel: bool = True,
        max_concurrent: int = 5
    ) -> list[IngestionResult]:
        """Ingest multiple documents in batch.

        Args:
            documents: List of document dictionaries with 'title', 'content', 'source_type', 'metadata'
            chunking_config: Chunking configuration
            parallel: Whether to process documents in parallel
            max_concurrent: Maximum concurrent document processing

        Returns:
            List of ingestion results
        """
        start_time = time.time()
        results: list[IngestionResult] = []

        if parallel:
            # Process in parallel with semaphore
            semaphore = asyncio.Semaphore(max_concurrent)

            async def process_with_semaphore(doc: dict[str, Any]) -> IngestionResult:
                async with semaphore:
                    return await self.ingest_document(
                        title=doc["title"],
                        content=doc["content"],
                        source_type=DocumentSource(doc.get("source_type", "text")),
                        metadata=doc.get("metadata"),
                        chunking_config=chunking_config
                    )

            tasks = [process_with_semaphore(doc) for doc in documents]
            results = await asyncio.gather(*tasks, return_exceptions=True)

            # Convert exceptions to error results
            final_results: list[IngestionResult] = []
            for result in results:
                if isinstance(result, Exception):
                    logger.error(f"Batch processing error: {result}")
                    # Create error result for failed document
                    final_results.append(IngestionResult(
                        document_id="",
                        title="Unknown",
                        source_type=DocumentSource.TEXT,
                        total_chunks=0,
                        total_characters=0,
                        total_tokens=0,
                        processing_time_ms=0,
                        chunk_ids=[],
                        status="error",
                        error_message=str(result)
                    ))
                else:
                    final_results.append(result)
            results = final_results
        else:
            # Process sequentially
            for doc in documents:
                result = await self.ingest_document(
                    title=doc["title"],
                    content=doc["content"],
                    source_type=DocumentSource(doc.get("source_type", "text")),
                    metadata=doc.get("metadata"),
                    chunking_config=chunking_config
                )
                results.append(result)

        total_time = (time.time() - start_time) * 1000
        successful = sum(1 for r in results if r.status == "success")
        failed = len(results) - successful

        logger.info(
            f"Batch ingestion completed: {successful} succeeded, {failed} failed, "
            f"total time: {total_time:.2f}ms"
        )

        return results

    def estimate_chunks(
        self,
        content: str,
        chunking_config: ChunkingConfig | None = None
    ) -> int:
        """Estimate the number of chunks for a document without processing.

        Args:
            content: Document content
            chunking_config: Chunking configuration

        Returns:
            Estimated number of chunks
        """
        chunking_config = chunking_config or ChunkingConfig()

        if chunking_config.strategy == ChunkingStrategy.TOKEN_BASED:
            tokens = len(content.split())
            return max(1, (tokens // chunking_config.tokens_per_chunk) + 1)
        else:
            # Rough estimate based on characters
            avg_chars_per_chunk = chunking_config.chunk_size * 0.7  # Account for overlap
            return max(1, int(len(content) / avg_chars_per_chunk))


# Singleton instance
_ingestion_service: DocumentIngestionService | None = None


def get_ingestion_service() -> DocumentIngestionService:
    """Get or create the ingestion service singleton.

    Returns:
        DocumentIngestionService instance
    """
    global _ingestion_service
    if _ingestion_service is None:
        _ingestion_service = DocumentIngestionService()
    return _ingestion_service


async def close_ingestion_service():
    """Close the ingestion service singleton."""
    global _ingestion_service
    if _ingestion_service is not None:
        _ingestion_service = None
        logger.info("Document ingestion service closed")
