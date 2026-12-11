"""Complete pipeline: PDF → Chunks → Embeddings → ChromaDB → Search.

This script demonstrates the full Phase 3 pipeline:
1. Process PDF (Phase 2)
2. Chunk text
3. Generate embeddings with Ollama
4. Store in ChromaDB
5. Search for relevant chunks
"""

import sys
from pathlib import Path
import time

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from ingestion import PDFProcessor
from ingestion.text_chunker import TextChunker
from database import ChromaManager


def print_separator(char="=", length=70):
    """Print separator line."""
    print(char * length)


def main(pdf_path: str):
    """Run complete pipeline on a PDF file."""
    
    print_separator()
    print("COMPLETE PIPELINE: PDF → CHUNKS → EMBEDDINGS → CHROMADB")
    print_separator()
    print()
    
    # ========================================================================
    # STEP 1: Process PDF (Phase 2)
    # ========================================================================
    print("STEP 1: Processing PDF...")
    print("-" * 70)
    
    processor = PDFProcessor()
    result = processor.process_pdf(pdf_path)
    
    if not result.success:
        print(f"✗ PDF processing failed: {result.error_message}")
        return
    
    doc = result.document
    print(f"✓ Processed: {doc.filename}")
    print(f"  Pages: {doc.total_pages}")
    print(f"  Text: {doc.get_total_text_length()} characters")
    print()
    
    # ========================================================================
    # STEP 2: Chunk Text
    # ========================================================================
    print("STEP 2: Chunking text...")
    print("-" * 70)
    
    chunker = TextChunker(
        chunk_size=1000,
        chunk_overlap=200,
        min_chunk_size=100
    )
    
    chunks = chunker.chunk_document(doc)
    stats = chunker.get_chunk_statistics(chunks)
    
    print(f"✓ Created {stats['total_chunks']} chunks")
    print(f"  Avg size: {stats['avg_chunk_size']:.0f} chars")
    print(f"  Range: {stats['min_chunk_size']}-{stats['max_chunk_size']} chars")
    print()
    
    # Show sample chunks
    print("Sample chunks:")
    for i, chunk in enumerate(chunks[:3]):
        print(f"  Chunk {i}: Page {chunk.metadata.page_number}, "
              f"{len(chunk.text)} chars")
        print(f"    Preview: {chunk.text[:80]}...")
    print()
    
    # ========================================================================
    # STEP 3: Initialize ChromaDB
    # ========================================================================
    print("STEP 3: Initializing ChromaDB...")
    print("-" * 70)
    
    chroma = ChromaManager(
        persist_directory="./data/chroma",
        collection_name="document_embeddings",
        ollama_base_url="http://localhost:11434",
        embedding_model="nomic-embed-text"
    )
    
    print("✓ ChromaDB initialized")
    
    # Test Ollama connection
    print("  Testing Ollama connection...")
    if chroma.embedding_generator.test_connection():
        print("  ✓ Ollama connection successful")
    else:
        print("  ✗ Ollama connection failed")
        print("  Make sure Ollama is running: ollama serve")
        print("  And the embedding model is available: ollama pull nomic-embed-text")
        return
    print()
    
    # ========================================================================
    # STEP 4: Generate Embeddings and Store
    # ========================================================================
    print("STEP 4: Generating embeddings and storing in ChromaDB...")
    print("-" * 70)
    print("This may take a moment...")
    print()
    
    start_time = time.time()
    embed_result = chroma.add_chunks(chunks, generate_embeddings=True)
    
    if not embed_result.success:
        print(f"✗ Embedding failed: {embed_result.error_message}")
        return
    
    print(f"✓ Embedded and stored {embed_result.chunks_embedded} chunks")
    print(f"  Time: {embed_result.processing_time_seconds:.2f}s")
    print(f"  Rate: {embed_result.chunks_embedded/embed_result.processing_time_seconds:.1f} chunks/sec")
    print()
    
    # ========================================================================
    # STEP 5: Collection Statistics
    # ========================================================================
    print("STEP 5: Collection statistics...")
    print("-" * 70)
    
    stats = chroma.get_collection_stats()
    print(f"Collection: {stats['collection_name']}")
    print(f"  Total chunks: {stats['total_chunks']}")
    print(f"  Unique documents: {stats['unique_documents']}")
    print(f"  Unique pages: {stats['unique_pages']}")
    print()
    
    # ========================================================================
    # STEP 6: Test Search
    # ========================================================================
    print("STEP 6: Testing semantic search...")
    print("-" * 70)
    
    # Test queries
    test_queries = [
        "What is RAG?",
        "PDF processing",
        "citations and page references"
    ]
    
    for query in test_queries:
        print(f"\nQuery: '{query}'")
        print("-" * 70)
        
        results = chroma.search(query, n_results=3)
        
        if results:
            print(f"Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                print(f"\n  Result {i}:")
                print(f"    Page: {result.chunk.metadata.page_number}")
                print(f"    Document: {result.chunk.metadata.document_name}")
                print(f"    Relevance: {result.relevance_score:.3f}")
                print(f"    Text: {result.chunk.text[:150]}...")
        else:
            print("  No results found")
    
    print()
    print_separator()
    print("✓ PIPELINE COMPLETE")
    print_separator()
    print()
    print("Your document is now indexed and searchable!")
    print()
    print("Next steps:")
    print("  1. Try different search queries")
    print("  2. Add more documents")
    print("  3. Integrate with LangGraph agent (Phase 4)")
    print()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python process_with_embeddings.py <pdf_path>")
        print()
        print("Example:")
        print("  python process_with_embeddings.py test_document.pdf")
        print()
        print("First create a test PDF if you haven't:")
        print("  python examples/create_test_pdf.py")
        sys.exit(1)
    
    pdf_file = sys.argv[1]
    
    if not Path(pdf_file).exists():
        print(f"Error: File not found: {pdf_file}")
        sys.exit(1)
    
    main(pdf_file)
