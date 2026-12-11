"""Integration tests for ChromaDB and embeddings.

NOTE: These tests require Ollama to be running with nomic-embed-text model.
Run: ollama pull nomic-embed-text
"""

import sys
from pathlib import Path
import time

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from database import ChromaManager
from database.models import DocumentChunk, ChunkMetadata


def test_chroma_initialization():
    """Test ChromaDB initialization."""
    print("=" * 70)
    print("TEST: ChromaDB Initialization")
    print("=" * 70)
    
    chroma = ChromaManager(
        persist_directory="./data/test_chroma",
        collection_name="test_collection"
    )
    
    print("✓ ChromaManager initialized successfully")
    print(f"  - Collection: {chroma.collection_name}")
    print(f"  - Persist dir: {chroma.persist_directory}")
    print()
    
    return chroma


def test_ollama_connection(chroma):
    """Test connection to Ollama."""
    print("=" * 70)
    print("TEST: Ollama Connection")
    print("=" * 70)
    
    success = chroma.embedding_generator.test_connection()
    
    if success:
        print("✓ Ollama connection successful")
        print("  - Embeddings can be generated")
    else:
        print("✗ Ollama connection failed")
        print("  Make sure:")
        print("    1. Ollama is running: ollama serve")
        print("    2. Model is installed: ollama pull nomic-embed-text")
        return False
    
    print()
    return True


def test_add_and_search(chroma):
    """Test adding chunks and searching."""
    print("=" * 70)
    print("TEST: Add Chunks and Search")
    print("=" * 70)
    
    # Create test chunks
    metadata1 = ChunkMetadata(
        document_id="test_doc_1",
        document_name="test.pdf",
        page_number=1,
        chunk_index=0,
        total_chunks_in_page=2,
        char_start=0,
        char_end=100
    )
    
    metadata2 = ChunkMetadata(
        document_id="test_doc_1",
        document_name="test.pdf",
        page_number=2,
        chunk_index=0,
        total_chunks_in_page=1,
        char_start=0,
        char_end=120
    )
    
    chunks = [
        DocumentChunk(
            chunk_id="test_1_p1_c0",
            text="Machine learning is a subset of artificial intelligence.",
            metadata=metadata1
        ),
        DocumentChunk(
            chunk_id="test_1_p2_c0",
            text="Deep learning uses neural networks with multiple layers.",
            metadata=metadata2
        )
    ]
    
    # Add chunks
    print("Adding chunks to ChromaDB...")
    result = chroma.add_chunks(chunks, generate_embeddings=True)
    
    if not result.success:
        print(f"✗ Failed to add chunks: {result.error_message}")
        return False
    
    print(f"✓ Added {result.chunks_embedded} chunks")
    print(f"  - Time: {result.processing_time_seconds:.2f}s")
    print()
    
    # Search
    print("Searching for 'neural networks'...")
    results = chroma.search("neural networks", n_results=2)
    
    if results:
        print(f"✓ Found {len(results)} results")
        for i, result in enumerate(results, 1):
            print(f"  Result {i}:")
            print(f"    - Page: {result.chunk.metadata.page_number}")
            print(f"    - Relevance: {result.relevance_score:.3f}")
            print(f"    - Text: {result.chunk.text[:60]}...")
    else:
        print("✗ No results found")
        return False
    
    print()
    return True


def test_collection_stats(chroma):
    """Test collection statistics."""
    print("=" * 70)
    print("TEST: Collection Statistics")
    print("=" * 70)
    
    stats = chroma.get_collection_stats()
    
    print("✓ Retrieved collection statistics")
    print(f"  - Total chunks: {stats['total_chunks']}")
    print(f"  - Unique documents: {stats['unique_documents']}")
    print(f"  - Unique pages: {stats['unique_pages']}")
    print()


def test_delete_document(chroma):
    """Test deleting a document."""
    print("=" * 70)
    print("TEST: Delete Document")
    print("=" * 70)
    
    success = chroma.delete_document("test_doc_1")
    
    if success:
        print("✓ Document deleted successfully")
    else:
        print("✗ Failed to delete document")
    
    print()


def run_all_tests():
    """Run all integration tests."""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 18 + "CHROMA INTEGRATION TESTS" + " " * 26 + "║")
    print("╚" + "=" * 68 + "╝")
    print("\n")
    print("NOTE: These tests require Ollama running with nomic-embed-text")
    print("      If not installed: ollama pull nomic-embed-text")
    print("\n")
    
    # Initialize ChromaDB
    chroma = test_chroma_initialization()
    
    # Test Ollama connection
    if not test_ollama_connection(chroma):
        print("\n⚠ Skipping remaining tests - Ollama not available")
        return False
    
    # Run tests
    tests = [
        lambda: test_add_and_search(chroma),
        lambda: test_collection_stats(chroma),
        lambda: test_delete_document(chroma),
    ]
    
    passed = 0
    failed = 0
    
    for test_func in tests:
        try:
            result = test_func()
            if result is not False:
                passed += 1
            else:
                failed += 1
        except Exception as e:
            failed += 1
            print(f"✗ ERROR: {e}\n")
    
    print("=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Total:  {passed + failed}")
    print("=" * 70)
    
    # Cleanup
    print("\nCleaning up test collection...")
    chroma.reset_collection()
    print("✓ Cleanup complete")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
