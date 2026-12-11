# Examples - PDF Ingestion Pipeline

This directory contains example scripts demonstrating the PDF ingestion pipeline.

## Available Scripts

### 1. Create Test PDF
**File:** `create_test_pdf.py`

Creates a sample multi-page PDF document for testing.

```bash
# Activate virtual environment first
venv\Scripts\activate

# Create test PDF
python examples/create_test_pdf.py

# Or specify custom output path
python examples/create_test_pdf.py my_test.pdf
```

**Output:** A 5-page PDF with structured content and metadata.

### 2. Process Sample PDF
**File:** `process_sample_pdf.py`

Processes a PDF file and displays detailed extraction results.

```bash
# Process a PDF file
python examples/process_sample_pdf.py path/to/document.pdf

# Example with test PDF
python examples/create_test_pdf.py
python examples/process_sample_pdf.py test_document.pdf
```

**Output:**
- Document summary (pages, file size, processing time)
- Page statistics (text pages vs empty pages)
- Document metadata
- Sample page previews
- Empty page warnings (for OCR)

## Quick Start

```bash
# 1. Activate virtual environment
venv\Scripts\activate

# 2. Create a test PDF
python examples/create_test_pdf.py

# 3. Process the test PDF
python examples/process_sample_pdf.py test_document.pdf
```

## Example Output

```
======================================================================
PROCESSING PDF: test_document.pdf
======================================================================

✓ SUCCESS: PDF processed successfully

----------------------------------------------------------------------
DOCUMENT SUMMARY
----------------------------------------------------------------------
Filename:       test_document.pdf
Total Pages:    5
File Size:      12,345 bytes
Processing Time: 0.15 seconds
Total Text:     2,450 characters

----------------------------------------------------------------------
PAGE STATISTICS
----------------------------------------------------------------------
Pages with text:    5
Empty pages (OCR):  0

----------------------------------------------------------------------
DOCUMENT METADATA
----------------------------------------------------------------------
title               : Test Document for Document Copilot
author              : Document Copilot System
subject             : PDF Ingestion Testing
keywords            : test, pdf, ingestion, rag, langchain

----------------------------------------------------------------------
SAMPLE PAGES (First 3 with text)
----------------------------------------------------------------------

--- Page 1 ---
Character count: 245
Preview: This is a test document created for the Document Copilot project.
The purpose of this PDF is to test the PDF ingestion pipeline...
```

## Testing with Your Own PDFs

```bash
# Process any PDF file
python examples/process_sample_pdf.py path/to/your/document.pdf
```

## Programmatic Usage

```python
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from ingestion import PDFProcessor

# Initialize processor
processor = PDFProcessor(min_text_length=10)

# Process a PDF
result = processor.process_pdf("document.pdf")

if result.success:
    doc = result.document
    print(f"Processed {doc.total_pages} pages")
    
    # Access pages
    for page in doc.pages:
        print(f"Page {page.page_number}: {page.char_count} chars")
        if page.has_text:
            print(page.text[:100])  # First 100 chars
else:
    print(f"Error: {result.error_message}")
```

## Testing Edge Cases

The ingestion pipeline handles various edge cases:

1. **Missing files**
   ```bash
   python examples/process_sample_pdf.py nonexistent.pdf
   # Output: Error: File not found
   ```

2. **Invalid file types**
   ```bash
   python examples/process_sample_pdf.py document.txt
   # Output: Error: Invalid file type
   ```

3. **Empty PDFs**
   - Automatically detected and reported

4. **Encrypted PDFs**
   - Detected and rejected with clear error message

5. **Corrupted PDFs**
   - Caught and reported without crashing

6. **Pages without text** (image-only)
   - Flagged as needing OCR
   - Page numbers preserved

## Next Steps

After verifying the ingestion pipeline:
1. Integrate with ChromaDB for embeddings
2. Add text chunking for RAG
3. Implement MongoDB storage
4. Build API endpoints
5. Add OCR support for image-only pages
