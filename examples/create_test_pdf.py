"""Create a simple test PDF for testing the ingestion pipeline.

This script creates a sample PDF with:
- Multiple pages
- Text content with page numbers
- Metadata (title, author, etc.)
"""

import sys
from pathlib import Path

try:
    import pymupdf
except ImportError:
    print("Error: PyMuPDF is not installed")
    print("Install it with: pip install pymupdf")
    sys.exit(1)


def create_test_pdf(output_path: str = "test_document.pdf"):
    """Create a test PDF document.
    
    Args:
        output_path: Where to save the PDF
    """
    # Create a new PDF
    doc = pymupdf.open()
    
    # Define page content
    pages_content = [
        {
            "title": "Introduction",
            "content": """This is a test document created for the Document Copilot project.

The purpose of this PDF is to test the PDF ingestion pipeline, which includes:
1. Text extraction
2. Page number preservation
3. Metadata extraction
4. Error handling

This is page 1 of the test document."""
        },
        {
            "title": "Technical Details",
            "content": """PDF Processing with PyMuPDF

PyMuPDF (also known as fitz) is a Python binding for MuPDF, a lightweight 
PDF and XPS viewer. It provides excellent performance for text extraction.

Key Features:
- Fast text extraction
- Metadata extraction
- Page-level operations
- Support for various document formats

This is page 2 of the test document."""
        },
        {
            "title": "RAG Architecture",
            "content": """Retrieval-Augmented Generation (RAG)

RAG is an AI framework that combines:
1. Information retrieval from a knowledge base
2. Language model generation capabilities

Benefits:
- Provides sources and citations
- Reduces hallucinations
- Allows for up-to-date information
- Domain-specific knowledge integration

This is page 3 of the test document."""
        },
        {
            "title": "Citation Example",
            "content": """Citations and Page References

In the Document Copilot system, every answer must include verifiable 
page citations. For example:

"The RAG architecture combines information retrieval with language 
model generation [Page 3]."

This ensures that:
- Users can verify information
- Sources are transparent
- Hallucinations are minimized

This is page 4 of the test document."""
        },
        {
            "title": "Conclusion",
            "content": """Test Document Summary

This test PDF contains 5 pages with structured content designed to test:
✓ Multi-page processing
✓ Text extraction accuracy
✓ Page number tracking
✓ Metadata handling

For questions about this document, refer to the specific page numbers above.

This is page 5 of the test document.

END OF DOCUMENT"""
        }
    ]
    
    # Create each page
    for i, page_data in enumerate(pages_content):
        # Create new page (A4 size)
        page = doc.new_page(width=595, height=842)
        
        # Add title
        page.insert_text(
            (50, 50),
            page_data["title"],
            fontsize=20,
            fontname="helv",
            color=(0, 0, 0.5)
        )
        
        # Add page number in header
        page.insert_text(
            (500, 30),
            f"Page {i + 1}",
            fontsize=10,
            fontname="helv",
            color=(0.5, 0.5, 0.5)
        )
        
        # Add content
        # Split content into lines to fit page
        words = page_data["content"].split()
        lines = []
        current_line = []
        
        for word in words:
            current_line.append(word)
            test_line = " ".join(current_line)
            # Simple word wrapping (approximate)
            if len(test_line) > 70:
                lines.append(" ".join(current_line[:-1]))
                current_line = [word]
        
        if current_line:
            lines.append(" ".join(current_line))
        
        # Insert lines
        y_position = 100
        for line in lines:
            page.insert_text(
                (50, y_position),
                line,
                fontsize=12,
                fontname="helv"
            )
            y_position += 20
            
            # Prevent overflow
            if y_position > 800:
                break
    
    # Set document metadata
    doc.set_metadata({
        "title": "Test Document for Document Copilot",
        "author": "Document Copilot System",
        "subject": "PDF Ingestion Testing",
        "keywords": "test, pdf, ingestion, rag, langchain",
        "creator": "PyMuPDF Test Script",
        "producer": "Document Copilot"
    })
    
    # Save the PDF
    doc.save(output_path)
    doc.close()
    
    print(f"✓ Test PDF created successfully: {output_path}")
    print(f"  Pages: {len(pages_content)}")
    print(f"  Size: {Path(output_path).stat().st_size:,} bytes")
    print()
    print("You can now test the ingestion pipeline with:")
    print(f"  python examples/process_sample_pdf.py {output_path}")


if __name__ == "__main__":
    output_file = "test_document.pdf"
    
    if len(sys.argv) > 1:
        output_file = sys.argv[1]
    
    create_test_pdf(output_file)
