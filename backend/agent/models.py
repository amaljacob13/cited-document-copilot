"""Data models for the RAG agent."""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class Citation:
    """Citation to a source document page."""
    document_name: str
    page_number: int
    relevance_score: float = 0.0
    
    def __str__(self) -> str:
        """Format citation as string."""
        return f"[{self.document_name}, Page {self.page_number}]"
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "document_name": self.document_name,
            "page_number": self.page_number,
            "relevance_score": self.relevance_score
        }


@dataclass
class RAGQuery:
    """Query to the RAG agent."""
    question: str
    document_id: Optional[str] = None
    max_chunks: int = 5
    min_relevance: float = 0.5
    
    def __post_init__(self):
        """Validate query."""
        if not self.question.strip():
            raise ValueError("Question cannot be empty")


@dataclass
class RAGResponse:
    """Response from the RAG agent."""
    query: str
    answer: str
    citations: List[Citation] = field(default_factory=list)
    has_sufficient_evidence: bool = False
    num_chunks_retrieved: int = 0
    context_used: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    
    def get_citations_text(self) -> str:
        """Get formatted citations text.
        
        Returns:
            Formatted string of all citations
        """
        if not self.citations:
            return "No citations available."
        
        # Group by document
        citations_by_doc = {}
        for citation in self.citations:
            doc_name = citation.document_name
            if doc_name not in citations_by_doc:
                citations_by_doc[doc_name] = []
            citations_by_doc[doc_name].append(citation.page_number)
        
        # Format
        lines = []
        for doc_name, pages in citations_by_doc.items():
            pages_sorted = sorted(set(pages))
            pages_str = ", ".join([f"Page {p}" for p in pages_sorted])
            lines.append(f"- {doc_name}: {pages_str}")
        
        return "\n".join(lines)
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "query": self.query,
            "answer": self.answer,
            "citations": [c.to_dict() for c in self.citations],
            "has_sufficient_evidence": self.has_sufficient_evidence,
            "num_chunks_retrieved": self.num_chunks_retrieved,
            "timestamp": self.timestamp.isoformat()
        }
    
    def format_full_response(self) -> str:
        """Format complete response with answer and citations.
        
        Returns:
            Formatted response string
        """
        output = []
        
        output.append("=" * 70)
        output.append("ANSWER")
        output.append("=" * 70)
        output.append(self.answer)
        output.append("")
        
        if self.citations:
            output.append("=" * 70)
            output.append("SOURCES")
            output.append("=" * 70)
            output.append(self.get_citations_text())
            output.append("")
        
        if not self.has_sufficient_evidence:
            output.append("⚠ Note: Limited evidence was available for this query.")
            output.append("")
        
        return "\n".join(output)
