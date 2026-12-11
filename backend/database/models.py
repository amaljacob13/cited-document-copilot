"""Data models for database operations."""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid


@dataclass
class ChunkMetadata:
    """Metadata for a document chunk.
    
    This metadata ensures we can always trace back to the exact page
    in the original PDF document for citation purposes.
    """
    document_id: str              # Unique document identifier
    document_name: str            # Original filename
    page_number: int              # PDF page number (1-indexed)
    chunk_index: int              # Chunk position within page (0-indexed)
    total_chunks_in_page: int     # Total chunks from this page
    char_start: int               # Start position in page text
    char_end: int                 # End position in page text
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for ChromaDB storage."""
        return {
            "document_id": self.document_id,
            "document_name": self.document_name,
            "page_number": self.page_number,
            "chunk_index": self.chunk_index,
            "total_chunks_in_page": self.total_chunks_in_page,
            "char_start": self.char_start,
            "char_end": self.char_end,
            "created_at": self.created_at.isoformat(),
        }
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "ChunkMetadata":
        """Create from dictionary."""
        return ChunkMetadata(
            document_id=data["document_id"],
            document_name=data["document_name"],
            page_number=int(data["page_number"]),
            chunk_index=int(data["chunk_index"]),
            total_chunks_in_page=int(data["total_chunks_in_page"]),
            char_start=int(data["char_start"]),
            char_end=int(data["char_end"]),
            created_at=datetime.fromisoformat(data["created_at"]),
        )


@dataclass
class DocumentChunk:
    """A chunk of text from a PDF document with citation metadata.
    
    Each chunk maintains a link back to its source page for accurate citations.
    """
    chunk_id: str                 # Unique chunk identifier
    text: str                     # Chunk text content
    metadata: ChunkMetadata       # Citation metadata
    embedding: Optional[List[float]] = None  # Vector embedding
    
    def __post_init__(self):
        """Validate chunk after initialization."""
        if not self.text.strip():
            raise ValueError("Chunk text cannot be empty")
        if self.metadata.page_number < 1:
            raise ValueError(f"Invalid page number: {self.metadata.page_number}")
    
    def get_citation(self) -> str:
        """Get formatted citation string."""
        return f"[{self.metadata.document_name}, Page {self.metadata.page_number}]"
    
    def to_chromadb_format(self) -> tuple[str, str, Dict[str, Any], Optional[List[float]]]:
        """Convert to ChromaDB format (id, document, metadata, embedding).
        
        Returns:
            Tuple of (id, text, metadata_dict, embedding)
        """
        return (
            self.chunk_id,
            self.text,
            self.metadata.to_dict(),
            self.embedding
        )


@dataclass
class EmbeddingResult:
    """Result of embedding generation."""
    success: bool
    chunks_embedded: int = 0
    error_message: Optional[str] = None
    processing_time_seconds: float = 0.0


@dataclass
class SearchResult:
    """Result from vector similarity search."""
    chunk: DocumentChunk
    distance: float               # Similarity score (lower is more similar)
    relevance_score: float        # Normalized relevance (0-1, higher is better)
    
    def __post_init__(self):
        """Calculate relevance score from distance."""
        # Convert distance to relevance score (assuming cosine distance)
        # Distance of 0 = perfect match (relevance 1.0)
        # Distance of 2 = opposite vectors (relevance 0.0)
        self.relevance_score = max(0.0, 1.0 - (self.distance / 2.0))
