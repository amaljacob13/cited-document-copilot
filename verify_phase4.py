"""Simple verification script for Phase 4 RAG Agent."""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("=" * 70)
print("PHASE 4 VERIFICATION")
print("=" * 70)
print()

# Test imports
print("1. Testing imports...")
try:
    from backend.agent import RAGAgent, RAGQuery, RAGResponse, Citation
    print("   ✓ Agent module imports successful")
except ImportError as e:
    print(f"   ✗ Import failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test model creation
print()
print("2. Testing model creation...")
try:
    citation = Citation(document_name="test.pdf", page_number=1, relevance_score=0.9)
    assert str(citation) == "[test.pdf, Page 1]"
    print("   ✓ Citation model works")
    
    response = RAGResponse(
        query="test",
        answer="test answer",
        citations=[citation],
        has_sufficient_evidence=True
    )
    assert response.has_sufficient_evidence == True
    print("   ✓ RAGResponse model works")
    
except Exception as e:
    print(f"   ✗ Model test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test ChromaDB integration
print()
print("3. Testing ChromaDB integration...")
try:
    from backend.database import ChromaManager
    chroma = ChromaManager(
        persist_directory="./data/test_verify",
        collection_name="verify_collection"
    )
    print("   ✓ ChromaDB manager initialized")
    
except Exception as e:
    print(f"   ✗ ChromaDB test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test agent initialization
print()
print("4. Testing RAG agent initialization...")
try:
    agent = RAGAgent(
        chroma_manager=chroma,
        ollama_base_url="http://localhost:11434",
        model_name="llama3.1:8b"
    )
    print("   ✓ RAG agent initialized successfully")
    print(f"      - Model: llama3.1:8b")
    print(f"      - Top-K: {agent.retrieval_top_k}")
    print(f"      - Min relevance: {agent.min_relevance_score}")
    
except Exception as e:
    print(f"   ✗ Agent initialization failed: {e}")
    print("      Note: Ollama must be running with llama3.1:8b model")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Cleanup
print()
print("5. Cleanup...")
try:
    chroma.reset_collection()
    print("   ✓ Test collection cleaned up")
except:
    pass

print()
print("=" * 70)
print("✓ PHASE 4 VERIFICATION COMPLETE")
print("=" * 70)
print()
print("All components working correctly!")
print()
print("Next steps:")
print("  1. Index documents: python examples/process_with_embeddings.py doc.pdf")
print("  2. Query documents: python examples/query_documents.py")
print()
