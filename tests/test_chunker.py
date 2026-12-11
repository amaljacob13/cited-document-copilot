"""Tests for text chunker."""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from ingestion import PDFProcessor
from ingestion.text_chunker import TextChunker
from ingestion.models import PDFPage, PDFDocument


def test_chunker_initialization():
    """Test chunker initialization."""
    print("=" * 70)
    print("TEST: Text Chunker Initialization")
    print("=" * 70)
    
    chunker = TextChunker(chunk_size=1000, chunk_overlap=200)
    print("✓ TextChunker initialized successfully")
    print(f"  - Chunk size: {chunker.chunk_size}")
    print(f"  - Overlap: {chunker.chunk_overlap}")
    print(f"  - Min size: {chunker.min_chunk_size}")
    print()


def test_chunk_small_page():
    """Test chunking a page smaller than chunk size."""
    print("=" * 70)
    print("TEST: Chunking Small Page")
    print("=" * 70)
    
    # Create a small test page
    page = PDFPage(
        page_number=1,
        text="This is a short page with less than chunk_size characters.",
        char_count=59,
        has_text=True,
        metadata={"document_name": "test.pdf"}
    )
    
    chunker = TextChunker(chunk_size=1000, chunk_overlap=200)
    chunks = chunker._chunk_page(page, "doc123", "test.pdf")
    
    assert len(chunks) == 1, "Small page should create 1 chunk"
    assert chunks[0].metadata.page_number == 1
    assert chunks[0].metadata.chunk_index == 0
    
    print("✓ Small page correctly created 1 chunk")
    print(f"  - Chunk ID: {chunks[0].chunk_id}")
    print(f"  - Text length: {len(chunks[0].text)}")
    print()


def test_chunk_large_page():
    """Test chunking a page larger than chunk size."""
    print("=" * 70)
    print("TEST: Chunking Large Page")
    print("=" * 70)
    
    # Create a large test page
    text = "This is a sentence. " * 100  # ~2000 characters
    page = PDFPage(
        page_number=1,
        text=text,
        char_count=len(text),
        has_text=True,
        metadata={"document_name": "test.pdf"}
    )
    
    chunker = TextChunker(chunk_size=500, chunk_overlap=100)
    chunks = chunker._chunk_page(page, "doc123", "test.pdf")
    
    assert len(chunks) > 1, "Large page should create multiple chunks"
    
    print(f"✓ Large page created {len(chunks)} chunks")
    for i, chunk in enumerate(chunks):
        print(f"  - Chunk {i}: {len(chunk.text)} chars, page {chunk.metadata.page_number}")
    print()


def test_chunk_metadata_preservation():
    """Test that chunking preserves page metadata."""
    print("=" * 70)
    print("TEST: Metadata Preservation")
    print("=" * 70)
    
    page = PDFPage(
        page_number=5,
        text="Some text. " * 50,
        char_count=550,
        has_text=True,
        metadata={"document_name": "important.pdf"}
    )
    
    chunker = TextChunker(chunk_size=200, chunk_overlap=50)
    chunks = chunker._chunk_page(page, "doc456", "important.pdf")
    
    # Check all chunks have correct metadata
    for chunk in chunks:
        assert chunk.metadata.document_id == "doc456"
        assert chunk.metadata.document_name == "important.pdf"
        assert chunk.metadata.page_number == 5
        assert chunk.chunk_id.startswith("doc456_p5_c")
    
    print("✓ All chunks have correct metadata")
    print(f"  - Document ID: {chunks[0].metadata.document_id}")
    print(f"  - Document name: {chunks[0].metadata.document_name}")
    print(f"  - Page number: {chunks[0].metadata.page_number}")
    print()


def test_chunk_statistics():
    """Test chunk statistics calculation."""
    print("=" * 70)
    print("TEST: Chunk Statistics")
    print("=" * 70)
    
    page = PDFPage(
        page_number=1,
        text="Text. " * 200,
        char_count=1200,
        has_text=True,
        metadata={"document_name": "test.pdf"}
    )
    
    chunker = TextChunker(chunk_size=400, chunk_overlap=100)
    chunks = chunker._chunk_page(page, "doc789", "test.pdf")
    
    stats = chunker.get_chunk_statistics(chunks)
    
    assert stats["total_chunks"] == len(chunks)
    assert stats["total_pages"] == 1
    
    print("✓ Statistics calculated correctly")
    print(f"  - Total chunks: {stats['total_chunks']}")
    print(f"  - Avg chunk size: {stats['avg_chunk_size']:.0f} chars")
    print(f"  - Min/Max: {stats['min_chunk_size']}/{stats['max_chunk_size']}")
    print()


def test_citation_generation():
    """Test citation string generation."""
    print("=" * 70)
    print("TEST: Citation Generation")
    print("=" * 70)
    
    page = PDFPage(
        page_number=42,
        text="Important information here.",
        char_count=27,
        has_text=True,
        metadata={"document_name": "research.pdf"}
    )
    
    chunker = TextChunker()
    chunks = chunker._chunk_page(page, "doc999", "research.pdf")
    
    citation = chunks[0].get_citation()
    assert "Page 42" in citation
    assert "research.pdf" in citation
    
    print("✓ Citation generated correctly")
    print(f"  - Citation: {citation}")
    print()


def run_all_tests():
    """Run all chunker tests."""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 22 + "CHUNKER TESTS" + " " * 33 + "║")
    print("╚" + "=" * 68 + "╝")
    print("\n")
    
    tests = [
        test_chunker_initialization,
        test_chunk_small_page,
        test_chunk_large_page,
        test_chunk_metadata_preservation,
        test_chunk_statistics,
        test_citation_generation,
    ]
    
    passed = 0
    failed = 0
    
    for test_func in tests:
        try:
            test_func()
            passed += 1
        except AssertionError as e:
            failed += 1
            print(f"✗ FAILED: {test_func.__name__}")
            print(f"  Error: {e}\n")
        except Exception as e:
            failed += 1
            print(f"✗ ERROR: {test_func.__name__}")
            print(f"  Exception: {e}\n")
    
    print("=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Total:  {passed + failed}")
    print("=" * 70)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
