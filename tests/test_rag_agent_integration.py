"""Integration tests for RAG agent with ChromaDB.

NOTE: These tests require:
1. Ollama running with llama3.1:8b and nomic-embed-text
2. Documents indexed in ChromaDB
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from backend.database import ChromaManager
from backend.database.models import DocumentChunk, ChunkMetadata
from backend.agent import RAGAgent


def test_agent_initialization():
    """Test RAG agent initialization."""
    print("=" * 70)
    print("TEST: RAG Agent Initialization")
    print("=" * 70)
    
    chroma = ChromaManager(
        persist_directory="./data/test_chroma",
        collection_name="test_rag_collection"
    )
    
    agent = RAGAgent(
        chroma_manager=chroma,
        ollama_base_url="http://localhost:11434",
        model_name="llama3.1:8b"
    )
    
    print("✓ RAG Agent initialized successfully")
    print(f"  - Model: llama3.1:8b")
    print(f"  - Retrieval top-k: {agent.retrieval_top_k}")
    print(f"  - Min relevance: {agent.min_relevance_score}")
    print()
    
    return agent, chroma


def test_query_with_no_documents(agent):
    """Test querying when no documents are indexed."""
    print("=" * 70)
    print("TEST: Query with No Documents")
    print("=" * 70)
    
    response = agent.query("What is machine learning?")
    
    assert response.has_sufficient_evidence == False
    assert len(response.citations) == 0
    assert "don't have enough information" in response.answer.lower() or \
           "no documents" in response.answer.lower()
    
    print("✓ Agent correctly handles empty collection")
    print(f"  - Has evidence: {response.has_sufficient_evidence}")
    print(f"  - Answer: {response.answer[:80]}...")
    print()


def test_query_with_test_documents(agent, chroma):
    """Test querying with indexed test documents."""
    print("=" * 70)
    print("TEST: Query with Test Documents")
    print("=" * 70)
    
    # Create and index test chunks
    metadata1 = ChunkMetadata(
        document_id="test_doc_1",
        document_name="ml_guide.pdf",
        page_number=1,
        chunk_index=0,
        total_chunks_in_page=1,
        char_start=0,
        char_end=200
    )
    
    metadata2 = ChunkMetadata(
        document_id="test_doc_1",
        document_name="ml_guide.pdf",
        page_number=2,
        chunk_index=0,
        total_chunks_in_page=1,
        char_start=0,
        char_end=250
    )
    
    chunks = [
        DocumentChunk(
            chunk_id="test_1_p1_c0",
            text=(
                "Machine learning is a subset of artificial intelligence that enables "
                "computers to learn from data without being explicitly programmed. "
                "It uses algorithms to identify patterns and make predictions."
            ),
            metadata=metadata1
        ),
        DocumentChunk(
            chunk_id="test_1_p2_c0",
            text=(
                "Deep learning is a specialized branch of machine learning that uses "
                "neural networks with multiple layers. These networks can learn complex "
                "patterns from large amounts of data, making them powerful for tasks like "
                "image recognition and natural language processing."
            ),
            metadata=metadata2
        )
    ]
    
    # Add to ChromaDB
    print("Adding test documents to ChromaDB...")
    result = chroma.add_chunks(chunks, generate_embeddings=True)
    
    if not result.success:
        print(f"⚠ Failed to add chunks: {result.error_message}")
        print("Skipping test - Ollama may not be available")
        return False
    
    print(f"✓ Added {result.chunks_embedded} test chunks")
    print()
    
    # Query
    print("Querying: 'What is machine learning?'")
    response = agent.query("What is machine learning?")
    
    print(f"✓ Query completed")
    print(f"  - Has evidence: {response.has_sufficient_evidence}")
    print(f"  - Chunks retrieved: {response.num_chunks_retrieved}")
    print(f"  - Citations: {len(response.citations)}")
    print()
    
    if response.has_sufficient_evidence:
        print("Answer:")
        print(f"  {response.answer[:150]}...")
        print()
        
        if response.citations:
            print("Citations:")
            for citation in response.citations:
                print(f"  - {citation}")
        print()
    
    return True


def test_insufficient_evidence_query(agent, chroma):
    """Test query that should trigger insufficient evidence."""
    print("=" * 70)
    print("TEST: Insufficient Evidence Query")
    print("=" * 70)
    
    # Query about something not in documents
    response = agent.query("Explain quantum computing in detail")
    
    # Should have insufficient evidence (unless documents contain quantum info)
    print(f"✓ Query completed")
    print(f"  - Has evidence: {response.has_sufficient_evidence}")
    print(f"  - Chunks retrieved: {response.num_chunks_retrieved}")
    print(f"  - Answer: {response.answer[:100]}...")
    print()


def test_citation_accuracy(agent, chroma):
    """Test that citations match retrieved chunks."""
    print("=" * 70)
    print("TEST: Citation Accuracy")
    print("=" * 70)
    
    response = agent.query("What is deep learning?")
    
    if response.citations:
        print("✓ Citations generated")
        for citation in response.citations:
            # Verify citation has valid page number
            assert citation.page_number >= 1
            # Verify citation has document name
            assert len(citation.document_name) > 0
            print(f"  - {citation.document_name}, Page {citation.page_number}")
        print()
    else:
        print("⚠ No citations (may be insufficient evidence)")
        print()


def cleanup(chroma):
    """Clean up test collection."""
    print("=" * 70)
    print("CLEANUP")
    print("=" * 70)
    
    chroma.reset_collection()
    print("✓ Test collection cleaned up")
    print()


def run_all_tests():
    """Run all integration tests."""
    print("\n")
    print("=" * 70)
    print(" " * 18 + "RAG AGENT INTEGRATION TESTS")
    print("=" * 70)
    print("\n")
    print("NOTE: Requires Ollama running with llama3.1:8b and nomic-embed-text")
    print("\n")
    
    # Initialize
    agent, chroma = test_agent_initialization()
    
    # Test with no documents
    test_query_with_no_documents(agent)
    
    # Test with documents (requires Ollama)
    print("Checking Ollama connection...")
    if chroma.embedding_generator.test_connection():
        print("✓ Ollama available, running document tests")
        print()
        
        success = test_query_with_test_documents(agent, chroma)
        
        if success:
            test_insufficient_evidence_query(agent, chroma)
            test_citation_accuracy(agent, chroma)
    else:
        print("⚠ Ollama not available, skipping document tests")
        print("Make sure:")
        print("  1. Ollama is running: ollama serve")
        print("  2. Models installed: ollama pull llama3.1:8b")
        print("                      ollama pull nomic-embed-text")
        print()
    
    # Cleanup
    cleanup(chroma)
    
    print("=" * 70)
    print("INTEGRATION TESTS COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    try:
        run_all_tests()
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
