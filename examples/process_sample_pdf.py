"""Example script to process a sample PDF file.

This script demonstrates how to:
1. Initialize the PDF processor
2. Process a PDF file
3. Extract text and metadata
4. Handle results and errors
"""

import sys
import json
from pathlib import Path

# Add backend to Python path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from ingestion import PDFProcessor


def print_separator(char="=", length=70):
    """Print a separator line."""
    print(char * length)


def process_pdf_file(filepath: str):
    """Process a PDF file and display results.
    
    Args:
        filepath: Path to PDF file
    """
    print_separator()
    print(f"PROCESSING PDF: {filepath}")
    print_separator()
    print()
    
    # Initialize processor
    processor = PDFProcessor(min_text_length=10)
    
    # Process the PDF
    result = processor.process_pdf(filepath)
    
    # Display results
    if result.success:
        print("✓ SUCCESS: PDF processed successfully")
        print()
        
        doc = result.document
        
        # Document summary
        print_separator("-")
        print("DOCUMENT SUMMARY")
        print_separator("-")
        print(f"Filename:       {doc.filename}")
        print(f"Total Pages:    {doc.total_pages}")
        print(f"File Size:      {doc.file_size_bytes:,} bytes")
        print(f"Processing Time: {result.processing_time_seconds:.2f} seconds")
        print(f"Total Text:     {doc.get_total_text_length():,} characters")
        print()
        
        # Page statistics
        text_pages = doc.get_text_pages()
        empty_pages = doc.get_empty_pages()
        
        print_separator("-")
        print("PAGE STATISTICS")
        print_separator("-")
        print(f"Pages with text:    {len(text_pages)}")
        print(f"Empty pages (OCR):  {len(empty_pages)}")
        print()
        
        # Document metadata
        if doc.document_metadata:
            print_separator("-")
            print("DOCUMENT METADATA")
            print_separator("-")
            for key, value in doc.document_metadata.items():
                if value:  # Only show non-empty values
                    print(f"{key:20s}: {value}")
            print()
        
        # Sample pages
        print_separator("-")
        print("SAMPLE PAGES (First 3 with text)")
        print_separator("-")
        for i, page in enumerate(text_pages[:3]):
            print(f"\n--- Page {page.page_number} ---")
            print(f"Character count: {page.char_count}")
            # Show first 200 characters
            preview = page.text[:200].strip()
            if len(page.text) > 200:
                preview += "..."
            print(f"Preview: {preview}")
        print()
        
        # Empty pages (need OCR)
        if empty_pages:
            print_separator("-")
            print("EMPTY PAGES (May require OCR)")
            print_separator("-")
            for page in empty_pages[:5]:  # Show first 5
                print(f"  - Page {page.page_number}")
            if len(empty_pages) > 5:
                print(f"  ... and {len(empty_pages) - 5} more")
            print()
        
        # Warnings
        if result.has_warnings():
            print_separator("-")
            print("⚠ WARNINGS")
            print_separator("-")
            for warning in result.warnings:
                print(f"  - {warning}")
            print()
        
        # Export option
        print_separator("-")
        print("EXPORT OPTIONS")
        print_separator("-")
        print("To export full text from a specific page:")
        print(f"  page = doc.get_page(1)")
        print(f"  print(page.text)")
        print()
        
    else:
        print("✗ FAILED: PDF processing failed")
        print()
        print(f"Error: {result.error_message}")
        print(f"Processing time: {result.processing_time_seconds:.2f} seconds")
        print()
        
        if result.has_warnings():
            print("Warnings:")
            for warning in result.warnings:
                print(f"  - {warning}")
            print()
    
    print_separator()
    print()


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python process_sample_pdf.py <path_to_pdf>")
        print()
        print("Example:")
        print("  python process_sample_pdf.py sample.pdf")
        print("  python process_sample_pdf.py ../uploads/document.pdf")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    
    # Check if file exists
    if not Path(pdf_path).exists():
        print(f"Error: File not found: {pdf_path}")
        sys.exit(1)
    
    # Process the PDF
    process_pdf_file(pdf_path)


if __name__ == "__main__":
    main()
