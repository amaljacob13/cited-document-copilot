"""Tests for RAG agent."""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from backend.agent import RAGAgent
from backend.agent.models import RAGQuery, RAGResponse, Citation


def test_rag_response_model():
    """Test RAG response model."""
    print("=" * 70)
    print("TEST: RAG Response Model")
    print("=" * 70)
    
    # Create test response
    citations = [
        Citation(document_name="test.pdf", page_number=1, relevance_score=0.9),
        Citation(document_name="test.pdf", page_number=2, relevance_score=0.8),
    ]
    
    response = RAGResponse(
        query="What is RAG?",
        answer="RAG stands for Retrieval-Augmented Generation.",
        citations=citations,
        has_sufficient_evidence=True,
        num_chunks_retrieved=3
    )
    
    assert response.query == "What is RAG?"
    assert len(response.citations) == 2
    assert response.has_sufficient_evidence == True
    
    print("✓ RAGResponse model works correctly")
    print(f"  - Query: {response.query}")
    print(f"  - Citations: {len(response.citations)}")
    print(f"  - Has evidence: {response.has_sufficient_evidence}")
    print()


def test_citation_formatting():
    """Test citation formatting."""
    print("=" * 70)
    print("TEST: Citation Formatting")
    print("=" * 70)
    
    citations = [
        Citation(document_name="research.pdf", page_number=5, relevance_score=0.95),
        Citation(document_name="research.pdf", page_number=7, relevance_score=0.85),
        Citation(document_name="manual.pdf", page_number=12, relevance_score=0.80),
    ]
    
    response = RAGResponse(
        query="Test query",
        answer="Test answer",
        citations=citations,
        has_sufficient_evidence=True
    )
    
    citations_text = response.get_citations_text()
    
    assert "research.pdf" in citations_text
    assert "Page 5" in citations_text
    assert "Page 7" in citations_text
    assert "manual.pdf" in citations_text
    assert "Page 12" in citations_text
    
    print("✓ Citations formatted correctly")
    print("Citations text:")
    print(citations_text)
    print()


def test_insufficient_evidence_response():
    """Test response when evidence is insufficient."""
    print("=" * 70)
    print("TEST: Insufficient Evidence Response")
    print("=" * 70)
    
    response = RAGResponse(
        query="Unanswerable question",
        answer="I don't have enough information to answer this question.",
        citations=[],
        has_sufficient_evidence=False,
        num_chunks_retrieved=0
    )
    
    assert response.has_sufficient_evidence == False
    assert len(response.citations) == 0
    assert "don't have enough information" in response.answer.lower()
    
    print("✓ Insufficient evidence response works correctly")
    print(f"  - Has evidence: {response.has_sufficient_evidence}")
    print(f"  - Citations: {len(response.citations)}")
    print(f"  - Answer: {response.answer[:60]}...")
    print()


def test_query_validation():
    """Test query validation."""
    print("=" * 70)
    print("TEST: Query Validation")
    print("=" * 70)
    
    # Valid query
    try:
        query = RAGQuery(question="What is machine learning?")
        print("✓ Valid query accepted")
    except ValueError:
        print("✗ Valid query rejected incorrectly")
        raise
    
    # Invalid query (empty)
    try:
        query = RAGQuery(question="   ")
        print("✗ Empty query accepted incorrectly")
        assert False, "Empty query should be rejected"
    except ValueError:
        print("✓ Empty query rejected correctly")
    
    print()


def test_response_dict_conversion():
    """Test converting response to dictionary."""
    print("=" * 70)
    print("TEST: Response Dictionary Conversion")
    print("=" * 70)
    
    citations = [
        Citation(document_name="doc.pdf", page_number=3, relevance_score=0.9)
    ]
    
    response = RAGResponse(
        query="Test",
        answer="Answer",
        citations=citations,
        has_sufficient_evidence=True,
        num_chunks_retrieved=2
    )
    
    result_dict = response.to_dict()
    
    assert "query" in result_dict
    assert "answer" in result_dict
    assert "citations" in result_dict
    assert "has_sufficient_evidence" in result_dict
    assert len(result_dict["citations"]) == 1
    
    print("✓ Response converted to dictionary correctly")
    print(f"  - Keys: {list(result_dict.keys())}")
    print()


def run_all_tests():
    """Run all RAG agent tests."""
    print("\n")
    print("=" * 70)
    print(" " * 24 + "RAG AGENT TESTS")
    print("=" * 70)
    print("\n")
    
    tests = [
        test_rag_response_model,
        test_citation_formatting,
        test_insufficient_evidence_response,
        test_query_validation,
        test_response_dict_conversion,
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
