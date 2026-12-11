"""Data models for PDF ingestion."""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime
from pathlib import Path


@dataclass
class PDFPage:
    """Represents a single page from a PDF document.
    
    Attributes:
        page_number: Page number (1-indexed)
        text: Extracted text content
        char_count: Number of characters extracted
        has_text: Whether page contains extractable text
        metadata: Additional page-level metadata
    """
    page_number: int
    text: str
    char_count: int
    has_text: bool
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate page data after initialization."""
        if self.page_number < 1:
            raise ValueError(f"Page number must be >= 1, got {self.page_number}")
        
        # Update has_text based on actual content
        self.has_text = len(self.text.strip()) > 0
        self.char_count = len(self.text)


@dataclass
class PDFDocument:
    """Represents a processed PDF document.
    
    Attributes:
        filename: Original filename
        filepath: Path to the PDF file
        total_pages: Total number of pages
        pages: List of processed pages
        document_metadata: Document-level metadata
        processing_timestamp: When document was processed
        file_size_bytes: Size of the PDF file
    """
    filename: str
    filepath: str
    total_pages: int
    pages: List[PDFPage]
    document_metadata: Dict[str, Any] = field(default_factory=dict)
    processing_timestamp: datetime = field(default_factory=datetime.now)
    file_size_bytes: int = 0
    
    def get_text_pages(self) -> List[PDFPage]:
        """Get only pages that have extractable text."""
        return [page for page in self.pages if page.has_text]
    
    def get_empty_pages(self) -> List[PDFPage]:
        """Get pages with no extractable text (may need OCR)."""
        return [page for page in self.pages if not page.has_text]
    
    def get_total_text_length(self) -> int:
        """Get total character count across all pages."""
        return sum(page.char_count for page in self.pages)
    
    def get_page(self, page_number: int) -> Optional[PDFPage]:
        """Get a specific page by number (1-indexed)."""
        for page in self.pages:
            if page.page_number == page_number:
                return page
        return None


@dataclass
class ProcessingResult:
    """Result of PDF processing operation.
    
    Attributes:
        success: Whether processing succeeded
        document: Processed document (if successful)
        error_message: Error description (if failed)
        warnings: List of non-fatal warnings
        processing_time_seconds: Time taken to process
    """
    success: bool
    document: Optional[PDFDocument] = None
    error_message: Optional[str] = None
    warnings: List[str] = field(default_factory=list)
    processing_time_seconds: float = 0.0
    
    def add_warning(self, warning: str) -> None:
        """Add a warning message."""
        self.warnings.append(warning)
    
    def has_warnings(self) -> bool:
        """Check if there are any warnings."""
        return len(self.warnings) > 0
