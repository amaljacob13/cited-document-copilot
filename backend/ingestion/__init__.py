"""PDF Ingestion Module.

This module handles PDF document processing:
- Text extraction from PDFs
- Page number preservation
- Metadata extraction
- Error handling for corrupted files
- Text chunking for RAG
"""

from .pdf_processor import PDFProcessor
from .models import PDFDocument, PDFPage, ProcessingResult
from .text_chunker import TextChunker

__all__ = [
    "PDFProcessor",
    "PDFDocument",
    "PDFPage",
    "ProcessingResult",
    "TextChunker",
]
