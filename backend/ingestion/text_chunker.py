"""Text chunking module for splitting documents into semantic chunks."""

import logging
import re
from typing import List, Tuple, Optional, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime
import uuid

from .models import PDFDocument, PDFPage


# Import or define chunk models here to avoid circular imports
try:
    from ..database.models import DocumentChunk, ChunkMetadata
except ImportError:
    # Define models inline if database module not available yet
    @dataclass
    class ChunkMetadata:
        """Metadata for a document chunk."""
        document_id: str
        document_name: str
        page_number: int
        chunk_index: int
        total_chunks_in_page: int
        char_start: int
        char_end: int
        created_at: datetime = field(default_factory=datetime.now)
        
        def to_dict(self) -> Dict[str, Any]:
            """Convert to dictionary."""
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
    
    @dataclass
    class DocumentChunk:
        """A chunk of text from a PDF document."""
        chunk_id: str
        text: str
        metadata: ChunkMetadata
        embedding: Optional[List[float]] = None
        
        def get_citation(self) -> str:
            """Get formatted citation string."""
            return f"[{self.metadata.document_name}, Page {self.metadata.page_number}]"
        
        def to_chromadb_format(self) -> tuple:
            """Convert to ChromaDB format."""
            return (
                self.chunk_id,
                self.text,
                self.metadata.to_dict(),
                self.embedding
            )

logger = logging.getLogger(__name__)


class TextChunker:
    """Splits PDF documents into chunks while preserving page citations.
    
    This chunker is structure-aware and maintains the connection between
    each chunk and its source page for accurate citations.
    """
    
    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        min_chunk_size: int = 100
    ):
        """Initialize text chunker.
        
        Args:
            chunk_size: Target size of each chunk in characters
            chunk_overlap: Overlap between consecutive chunks
            min_chunk_size: Minimum viable chunk size
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_chunk_size = min_chunk_size
        
        logger.info(
            f"TextChunker initialized: chunk_size={chunk_size}, "
            f"overlap={chunk_overlap}, min_size={min_chunk_size}"
        )
    
    def chunk_document(
        self,
        document: PDFDocument,
        document_id: Optional[str] = None
    ) -> List[DocumentChunk]:
        """Chunk a PDF document into smaller pieces with metadata.
        
        Args:
            document: Processed PDF document
            document_id: Unique identifier for the document (auto-generated if None)
            
        Returns:
            List of document chunks with citation metadata
        """
        if document_id is None:
            document_id = str(uuid.uuid4())
        
        all_chunks = []
        
        # Process each page separately to preserve page citations
        for page in document.get_text_pages():
            page_chunks = self._chunk_page(
                page=page,
                document_id=document_id,
                document_name=document.filename
            )
            all_chunks.extend(page_chunks)
        
        logger.info(
            f"Chunked document '{document.filename}': "
            f"{len(all_chunks)} chunks from {document.total_pages} pages"
        )
        
        return all_chunks
    
    def _chunk_page(
        self,
        page: PDFPage,
        document_id: str,
        document_name: str
    ) -> List[DocumentChunk]:
        """Chunk a single page into smaller pieces.
        
        Args:
            page: PDF page to chunk
            document_id: Document identifier
            document_name: Document filename
            
        Returns:
            List of chunks from this page
        """
        if not page.has_text:
            return []
        
        text = page.text.strip()
        
        # If page is smaller than chunk size, treat as single chunk
        if len(text) <= self.chunk_size:
            chunk_id = f"{document_id}_p{page.page_number}_c0"
            metadata = ChunkMetadata(
                document_id=document_id,
                document_name=document_name,
                page_number=page.page_number,
                chunk_index=0,
                total_chunks_in_page=1,
                char_start=0,
                char_end=len(text)
            )
            return [DocumentChunk(
                chunk_id=chunk_id,
                text=text,
                metadata=metadata
            )]
        
        # Split page into chunks with overlap
        chunks = []
        chunk_index = 0
        start = 0
        
        while start < len(text):
            # Determine chunk end position
            end = start + self.chunk_size
            
            # If this would be the last chunk and it's too small, extend previous
            if end >= len(text):
                end = len(text)
            elif len(text) - end < self.min_chunk_size:
                # Last chunk would be too small, extend this chunk to include it
                end = len(text)
            else:
                # Try to break at a sentence boundary
                end = self._find_sentence_break(text, start, end)
            
            chunk_text = text[start:end].strip()
            
            if len(chunk_text) >= self.min_chunk_size:
                chunk_id = f"{document_id}_p{page.page_number}_c{chunk_index}"
                
                metadata = ChunkMetadata(
                    document_id=document_id,
                    document_name=document_name,
                    page_number=page.page_number,
                    chunk_index=chunk_index,
                    total_chunks_in_page=0,  # Will update later
                    char_start=start,
                    char_end=end
                )
                
                chunks.append(DocumentChunk(
                    chunk_id=chunk_id,
                    text=chunk_text,
                    metadata=metadata
                ))
                
                chunk_index += 1
            
            # Move start position with overlap
            if end >= len(text):
                break
            
            start = end - self.chunk_overlap
            
            # Ensure we make progress
            if start <= chunks[-1].metadata.char_start if chunks else 0:
                start = end
        
        # Update total_chunks_in_page for all chunks
        total_chunks = len(chunks)
        for chunk in chunks:
            chunk.metadata.total_chunks_in_page = total_chunks
        
        return chunks
    
    def _find_sentence_break(self, text: str, start: int, end: int) -> int:
        """Find a good sentence boundary near the end position.
        
        Args:
            text: Full text
            start: Start position
            end: Desired end position
            
        Returns:
            Adjusted end position at sentence boundary
        """
        # Look for sentence terminators within a window
        window_size = 100
        search_start = max(end - window_size, start)
        search_text = text[search_start:end]
        
        # Look for sentence endings (., !, ?, \n\n)
        sentence_patterns = [
            r'\.\s+',      # Period followed by space
            r'\!\s+',      # Exclamation followed by space
            r'\?\s+',      # Question mark followed by space
            r'\n\n',       # Double newline (paragraph break)
        ]
        
        best_break = end
        best_distance = float('inf')
        
        for pattern in sentence_patterns:
            for match in re.finditer(pattern, search_text):
                match_pos = search_start + match.end()
                distance = abs(match_pos - end)
                
                if distance < best_distance:
                    best_distance = distance
                    best_break = match_pos
        
        # Only use the sentence break if it's not too far from target
        if best_distance < window_size:
            return best_break
        
        return end
    
    def get_chunk_statistics(self, chunks: List[DocumentChunk]) -> dict:
        """Get statistics about chunks.
        
        Args:
            chunks: List of document chunks
            
        Returns:
            Dictionary with chunk statistics
        """
        if not chunks:
            return {
                "total_chunks": 0,
                "avg_chunk_size": 0,
                "min_chunk_size": 0,
                "max_chunk_size": 0,
                "total_pages": 0,
            }
        
        chunk_sizes = [len(chunk.text) for chunk in chunks]
        pages = set(chunk.metadata.page_number for chunk in chunks)
        
        return {
            "total_chunks": len(chunks),
            "avg_chunk_size": sum(chunk_sizes) / len(chunk_sizes),
            "min_chunk_size": min(chunk_sizes),
            "max_chunk_size": max(chunk_sizes),
            "total_pages": len(pages),
        }
