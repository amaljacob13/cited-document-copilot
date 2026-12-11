"""Query documents using the RAG agent.

This script demonstrates the complete RAG pipeline:
1. Load indexed documents from ChromaDB
2. Ask questions
3. Get answers with page citations
4. Handle insufficient evidence cases
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from backend.database import ChromaManager
from backend.agent import RAGAgent


def print_separator(char="=", length=70):
    """Print separator line."""
    print(char * length)


def ask_question(agent: RAGAgent, question: str, document_id: Optional[str] = None):
    """Ask a question and display the response.
    
    Args:
        agent: RAG agent instance
        question: Question to ask
        document_id: Optional document ID to filter by
    """
    print_separator()
    print(f"QUESTION: {question}")
    print_separator()
    print()
    
    # Query the agent
    response = agent.query(question=question, document_id=document_id)
    
    # Display answer
    print("ANSWER:")
    print("-" * 70)
    print(response.answer)
    print()
    
    # Display citations
    if response.citations:
        print("SOURCES:")
        print("-" * 70)
        print(response.get_citations_text())
        print()
        
        # Show relevance scores
        print("Relevance Scores:")
        for citation in response.citations:
            print(f"  - {citation.document_name}, Page {citation.page_number}: "
                  f"{citation.relevance_score:.3f}")
        print()
    else:
        print("⚠ No sources cited (insufficient evidence)")
        print()
    
    # Display metadata
    print("METADATA:")
    print("-" * 70)
    print(f"Evidence sufficient: {'Yes' if response.has_sufficient_evidence else 'No'}")
    print(f"Chunks retrieved: {response.num_chunks_retrieved}")
    print()


def main():
    """Main entry point."""
    
    print_separator()
    print("RAG AGENT - DOCUMENT Q&A WITH CITATIONS")
    print_separator()
    print()
    
    # Initialize ChromaDB
    print("Step 1: Initializing ChromaDB...")
    print("-" * 70)
    
    chroma = ChromaManager(
        persist_directory="./data/chroma",
        collection_name="document_embeddings"
    )
    
    # Check collection stats
    stats = chroma.get_collection_stats()
    print(f"✓ ChromaDB initialized")
    print(f"  Collection: {stats['collection_name']}")
    print(f"  Total chunks: {stats['total_chunks']}")
    print(f"  Unique documents: {stats['unique_documents']}")
    print()
    
    if stats['total_chunks'] == 0:
        print("⚠ WARNING: No documents indexed!")
        print()
        print("Please index documents first:")
        print("  python examples/process_with_embeddings.py document.pdf")
        print()
        return
    
    # Initialize RAG agent
    print("Step 2: Initializing RAG Agent...")
    print("-" * 70)
    
    agent = RAGAgent(
        chroma_manager=chroma,
        ollama_base_url="http://localhost:11434",
        model_name="llama3.1:8b",
        temperature=0.1,
        retrieval_top_k=5,
        min_relevance_score=0.5
    )
    
    print("✓ RAG Agent initialized")
    print("  Model: llama3.1:8b")
    print("  Temperature: 0.1 (factual)")
    print("  Retrieval: top 5 chunks")
    print()
    
    # Interactive mode or predefined questions
    if len(sys.argv) > 1:
        # Question provided as argument
        question = " ".join(sys.argv[1:])
        ask_question(agent, question)
    else:
        # Demo mode with example questions
        print("Step 3: Running demo queries...")
        print("-" * 70)
        print()
        
        demo_questions = [
            "What is RAG and how does it work?",
            "Explain PDF processing with PyMuPDF",
            "What are citations and page references?",
            "How does quantum computing work?",  # Should trigger insufficient evidence
        ]
        
        for i, question in enumerate(demo_questions, 1):
            print(f"\n{'='*70}")
            print(f"DEMO QUERY {i}/{len(demo_questions)}")
            print(f"{'='*70}\n")
            ask_question(agent, question)
            
            if i < len(demo_questions):
                input("Press Enter to continue to next question...")
                print()
        
        print_separator()
        print("DEMO COMPLETE")
        print_separator()
        print()
        print("To ask custom questions:")
        print("  python examples/query_documents.py 'Your question here'")
        print()


if __name__ == "__main__":
    from typing import Optional
    
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
