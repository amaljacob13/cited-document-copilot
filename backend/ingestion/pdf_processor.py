"""PDF Processing Module using PyMuPDF."""

import logging
import time
from pathlib import Path
from typing import Optional, Dict, Any

import pymupdf  # PyMuPDF

from .models import PDFDocument, PDFPage, ProcessingResult

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PDFProcessor:
    """Handles PDF document processing with PyMuPDF.
    
    This class provides methods to:
    - Extract text from PDF files
    - Preserve page numbers (1-indexed)
    - Extract metadata
    - Handle errors gracefully
    """
    
    def __init__(self, min_text_length: int = 10):
        """Initialize PDF processor.
        
        Args:
            min_text_length: Minimum characters to consider a page as having text
        """
        self.min_text_length = min_text_length
        logger.info(f"PDFProcessor initialized with min_text_length={min_text_length}")
    
    def process_pdf(self, filepath: str) -> ProcessingResult:
        """Process a PDF file and extract all text and metadata.
        
        Args:
            filepath: Path to the PDF file
            
        Returns:
            ProcessingResult containing document or error information
        """
        start_time = time.time()
        filepath_obj = Path(filepath)
        
        # Validate file exists
        if not filepath_obj.exists():
            return ProcessingResult(
                success=False,
                error_message=f"File not found: {filepath}"
            )
        
        # Validate file extension
        if filepath_obj.suffix.lower() != '.pdf':
            return ProcessingResult(
                success=False,
                error_message=f"Invalid file type: {filepath_obj.suffix}. Expected .pdf"
            )
        
        # Get file size
        try:
            file_size = filepath_obj.stat().st_size
        except Exception as e:
            return ProcessingResult(
                success=False,
                error_message=f"Cannot access file: {e}"
            )
        
        # Validate file is not empty
        if file_size == 0:
            return ProcessingResult(
                success=False,
                error_message="PDF file is empty (0 bytes)"
            )
        
        # Process the PDF
        try:
            result = self._extract_from_pdf(filepath_obj, file_size)
            result.processing_time_seconds = time.time() - start_time
            logger.info(
                f"Processed {filepath_obj.name}: "
                f"{result.document.total_pages if result.document else 0} pages in "
                f"{result.processing_time_seconds:.2f}s"
            )
            return result
            
        except Exception as e:
            logger.error(f"Unexpected error processing {filepath}: {e}")
            return ProcessingResult(
                success=False,
                error_message=f"Unexpected error: {str(e)}",
                processing_time_seconds=time.time() - start_time
            )
    
    def _extract_from_pdf(
        self, 
        filepath: Path, 
        file_size: int
    ) -> ProcessingResult:
        """Extract text and metadata from PDF file.
        
        Args:
            filepath: Path object to PDF file
            file_size: Size of file in bytes
            
        Returns:
            ProcessingResult with extracted data
        """
        result = ProcessingResult(success=False)
        doc = None
        
        try:
            # Open PDF document
            doc = pymupdf.open(str(filepath))
            
            # Check if PDF is encrypted
            if doc.is_encrypted:
                return ProcessingResult(
                    success=False,
                    error_message="PDF is encrypted and cannot be processed"
                )
            
            # Extract document metadata
            doc_metadata = self._extract_document_metadata(doc)
            
            # Process each page
            pages = []
            empty_page_count = 0
            
            for page_num in range(len(doc)):
                try:
                    page = doc[page_num]
                    page_data = self._extract_page_text(
                        page, 
                        page_num + 1,  # Convert to 1-indexed
                        filepath.name
                    )
                    pages.append(page_data)
                    
                    if not page_data.has_text:
                        empty_page_count += 1
                        
                except Exception as e:
                    logger.warning(f"Error processing page {page_num + 1}: {e}")
                    result.add_warning(f"Page {page_num + 1}: {str(e)}")
                    # Add empty page placeholder
                    pages.append(PDFPage(
                        page_number=page_num + 1,
                        text="",
                        char_count=0,
                        has_text=False,
                        metadata={
                            "document_name": filepath.name,
                            "error": str(e)
                        }
                    ))
            
            # Create document object
            document = PDFDocument(
                filename=filepath.name,
                filepath=str(filepath),
                total_pages=len(doc),
                pages=pages,
                document_metadata=doc_metadata,
                file_size_bytes=file_size
            )
            
            # Add warnings for empty pages
            if empty_page_count > 0:
                result.add_warning(
                    f"{empty_page_count} page(s) contain no extractable text. "
                    "These may be image-only pages requiring OCR."
                )
            
            result.success = True
            result.document = document
            
            return result
            
        except pymupdf.FileDataError as e:
            return ProcessingResult(
                success=False,
                error_message=f"Corrupted or invalid PDF file: {e}"
            )
            
        except pymupdf.EmptyFileError:
            return ProcessingResult(
                success=False,
                error_message="PDF file is empty or contains no pages"
            )
            
        except Exception as e:
            logger.error(f"Error extracting from PDF: {e}")
            return ProcessingResult(
                success=False,
                error_message=f"Failed to extract PDF content: {str(e)}"
            )
            
        finally:
            if doc:
                doc.close()
    
    def _extract_page_text(
        self, 
        page: Any, 
        page_number: int,
        document_name: str
    ) -> PDFPage:
        """Extract text from a single PDF page.
        
        Args:
            page: PyMuPDF page object
            page_number: Page number (1-indexed)
            document_name: Name of the document
            
        Returns:
            PDFPage object with extracted text and metadata
        """
        try:
            # Extract text from page
            text = page.get_text()
            
            # Clean the text
            text = text.strip()
            
            # Determine if page has meaningful text
            has_text = len(text) >= self.min_text_length
            
            # Build page metadata
            metadata = {
                "document_name": document_name,
                "page_number": page_number,
                "width": page.rect.width,
                "height": page.rect.height,
                "rotation": page.rotation,
            }
            
            # Try to get additional page metadata
            try:
                metadata["mediabox"] = {
                    "x0": page.mediabox.x0,
                    "y0": page.mediabox.y0,
                    "x1": page.mediabox.x1,
                    "y1": page.mediabox.y1,
                }
            except Exception:
                pass
            
            return PDFPage(
                page_number=page_number,
                text=text,
                char_count=len(text),
                has_text=has_text,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error extracting text from page {page_number}: {e}")
            raise
    
    def _extract_document_metadata(self, doc: Any) -> Dict[str, Any]:
        """Extract metadata from PDF document.
        
        Args:
            doc: PyMuPDF document object
            
        Returns:
            Dictionary of document metadata
        """
        metadata = {}
        
        try:
            # Get PyMuPDF metadata
            pdf_metadata = doc.metadata
            
            if pdf_metadata:
                # Standard PDF metadata fields
                metadata["title"] = pdf_metadata.get("title", "")
                metadata["author"] = pdf_metadata.get("author", "")
                metadata["subject"] = pdf_metadata.get("subject", "")
                metadata["keywords"] = pdf_metadata.get("keywords", "")
                metadata["creator"] = pdf_metadata.get("creator", "")
                metadata["producer"] = pdf_metadata.get("producer", "")
                metadata["creation_date"] = pdf_metadata.get("creationDate", "")
                metadata["modification_date"] = pdf_metadata.get("modDate", "")
            
            # Document properties
            metadata["page_count"] = len(doc)
            metadata["is_encrypted"] = doc.is_encrypted
            metadata["is_pdf"] = doc.is_pdf
            
        except Exception as e:
            logger.warning(f"Error extracting document metadata: {e}")
        
        return metadata
    
    def get_page_count(self, filepath: str) -> Optional[int]:
        """Quickly get page count without full processing.
        
        Args:
            filepath: Path to PDF file
            
        Returns:
            Number of pages or None if error
        """
        try:
            doc = pymupdf.open(filepath)
            page_count = len(doc)
            doc.close()
            return page_count
        except Exception as e:
            logger.error(f"Error getting page count for {filepath}: {e}")
            return None
    
    def validate_pdf(self, filepath: str) -> tuple[bool, Optional[str]]:
        """Validate if file is a readable PDF.
        
        Args:
            filepath: Path to PDF file
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        filepath_obj = Path(filepath)
        
        # Check file exists
        if not filepath_obj.exists():
            return False, f"File not found: {filepath}"
        
        # Check extension
        if filepath_obj.suffix.lower() != '.pdf':
            return False, f"Invalid file extension: {filepath_obj.suffix}"
        
        # Try to open with PyMuPDF
        try:
            doc = pymupdf.open(str(filepath))
            
            if doc.is_encrypted:
                doc.close()
                return False, "PDF is encrypted"
            
            if len(doc) == 0:
                doc.close()
                return False, "PDF contains no pages"
            
            doc.close()
            return True, None
            
        except pymupdf.FileDataError:
            return False, "Corrupted or invalid PDF file"
        except Exception as e:
            return False, f"Cannot open PDF: {str(e)}"
