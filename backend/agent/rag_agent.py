"""LangGraph RAG Agent for question answering with citations.

This agent:
1. Retrieves relevant chunks from ChromaDB
2. Generates answers using Ollama (llama3.1:8b)
3. Includes exact page citations
4. Refuses to answer when evidence is insufficient
"""

import logging
from typing import List, Optional, Dict, Any, TypedDict, Annotated
import operator

from langgraph.graph import StateGraph, END
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from backend.database import ChromaManager
from backend.database.models import SearchResult
from backend.agent.models import RAGQuery, RAGResponse, Citation

logger = logging.getLogger(__name__)


class AgentState(TypedDict):
    """State for the RAG agent workflow."""
    query: str
    document_id: Optional[str]
    retrieved_chunks: List[SearchResult]
    context: str
    answer: str
    citations: List[Citation]
    has_sufficient_evidence: bool
    error_message: Optional[str]


class RAGAgent:
    """LangGraph-based RAG agent with citation verification.
    
    This agent ensures all answers are grounded in retrieved documents
    and includes exact page citations.
    """
    
    def __init__(
        self,
        chroma_manager: ChromaManager,
        ollama_base_url: str = "http://localhost:11434",
        model_name: str = "llama3.1:8b",
        temperature: float = 0.1,
        retrieval_top_k: int = 5,
        min_relevance_score: float = 0.5
    ):
        """Initialize RAG agent.
        
        Args:
            chroma_manager: ChromaDB manager instance
            ollama_base_url: Ollama API URL
            model_name: LLM model to use
            temperature: Generation temperature (lower = more factual)
            retrieval_top_k: Number of chunks to retrieve
            min_relevance_score: Minimum relevance score to consider
        """
        self.chroma_manager = chroma_manager
        self.retrieval_top_k = retrieval_top_k
        self.min_relevance_score = min_relevance_score
        
        # Initialize LLM
        self.llm = ChatOllama(
            base_url=ollama_base_url,
            model=model_name,
            temperature=temperature
        )
        
        # Build LangGraph workflow
        self.graph = self._build_graph()
        
        logger.info(
            f"RAGAgent initialized: model={model_name}, "
            f"top_k={retrieval_top_k}, min_score={min_relevance_score}"
        )
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow.
        
        Workflow:
        1. retrieve_chunks: Get relevant chunks from ChromaDB
        2. check_evidence: Determine if evidence is sufficient
        3. generate_answer OR generate_insufficient_response
        """
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("retrieve_chunks", self._retrieve_chunks)
        workflow.add_node("check_evidence", self._check_evidence)
        workflow.add_node("generate_answer", self._generate_answer)
        workflow.add_node("generate_insufficient_response", self._generate_insufficient_response)
        
        # Define edges
        workflow.set_entry_point("retrieve_chunks")
        workflow.add_edge("retrieve_chunks", "check_evidence")
        
        # Conditional branching based on evidence sufficiency
        workflow.add_conditional_edges(
            "check_evidence",
            self._route_based_on_evidence,
            {
                "sufficient": "generate_answer",
                "insufficient": "generate_insufficient_response"
            }
        )
        
        workflow.add_edge("generate_answer", END)
        workflow.add_edge("generate_insufficient_response", END)
        
        return workflow.compile()
    
    def _retrieve_chunks(self, state: AgentState) -> AgentState:
        """Retrieve relevant chunks from ChromaDB.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with retrieved chunks
        """
        query = state["query"]
        document_id = state.get("document_id")
        
        logger.info(f"Retrieving chunks for query: '{query[:50]}...'")
        
        # Build metadata filter if document_id provided
        where_filter = None
        if document_id:
            where_filter = {"document_id": document_id}
            logger.info(f"Filtering by document_id: {document_id}")
        
        # Retrieve from ChromaDB
        results = self.chroma_manager.search(
            query=query,
            n_results=self.retrieval_top_k,
            where=where_filter
        )
        
        # Filter by minimum relevance score
        filtered_results = [
            r for r in results 
            if r.relevance_score >= self.min_relevance_score
        ]
        
        logger.info(
            f"Retrieved {len(results)} chunks, "
            f"{len(filtered_results)} above threshold ({self.min_relevance_score})"
        )
        
        state["retrieved_chunks"] = filtered_results
        return state
    
    def _check_evidence(self, state: AgentState) -> AgentState:
        """Check if retrieved evidence is sufficient.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with sufficiency flag
        """
        chunks = state["retrieved_chunks"]
        
        # Evidence is insufficient if:
        # 1. No chunks retrieved
        # 2. All chunks have very low relevance
        # 3. Retrieved chunks are too short
        
        if not chunks:
            state["has_sufficient_evidence"] = False
            logger.info("No chunks retrieved - insufficient evidence")
            return state
        
        # Check if top result has decent relevance
        top_relevance = chunks[0].relevance_score
        if top_relevance < 0.6:
            state["has_sufficient_evidence"] = False
            logger.info(f"Top relevance too low ({top_relevance:.3f}) - insufficient evidence")
            return state
        
        # Check total content length
        total_chars = sum(len(chunk.chunk.text) for chunk in chunks)
        if total_chars < 100:
            state["has_sufficient_evidence"] = False
            logger.info(f"Total content too short ({total_chars} chars) - insufficient evidence")
            return state
        
        state["has_sufficient_evidence"] = True
        logger.info(f"Evidence sufficient: {len(chunks)} chunks, top score {top_relevance:.3f}")
        return state
    
    def _route_based_on_evidence(self, state: AgentState) -> str:
        """Route to appropriate node based on evidence sufficiency.
        
        Args:
            state: Current agent state
            
        Returns:
            Next node name
        """
        if state["has_sufficient_evidence"]:
            return "sufficient"
        else:
            return "insufficient"
    
    def _generate_answer(self, state: AgentState) -> AgentState:
        """Generate answer from retrieved chunks using LLM.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with answer and citations
        """
        query = state["query"]
        chunks = state["retrieved_chunks"]
        
        # Build context from retrieved chunks
        context_parts = []
        citations_list = []
        seen_pages = set()
        
        for i, result in enumerate(chunks):
            chunk = result.chunk
            metadata = chunk.metadata
            
            # Add to context
            context_parts.append(
                f"[Source {i+1}: {metadata.document_name}, Page {metadata.page_number}]\n"
                f"{chunk.text}\n"
            )
            
            # Track unique citations
            page_key = (metadata.document_name, metadata.page_number)
            if page_key not in seen_pages:
                citations_list.append(Citation(
                    document_name=metadata.document_name,
                    page_number=metadata.page_number,
                    relevance_score=result.relevance_score
                ))
                seen_pages.add(page_key)
        
        context = "\n".join(context_parts)
        state["context"] = context
        state["citations"] = citations_list
        
        # Create prompt
        system_prompt = """You are a helpful assistant that answers questions based ONLY on the provided context.

CRITICAL RULES:
1. Use ONLY information from the provided sources
2. Include page citations in your answer using the format [Page X]
3. If the context doesn't fully answer the question, say so clearly
4. NEVER invent information, page numbers, or citations
5. Be concise and direct

If you reference information, you MUST cite the page number."""

        user_prompt = f"""Context from documents:

{context}

Question: {query}

Answer the question based ONLY on the context above. Include page citations in your answer."""

        # Generate answer
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        try:
            response = self.llm.invoke(messages)
            answer = response.content
            
            logger.info(f"Generated answer: {answer[:100]}...")
            
            state["answer"] = answer
            
        except Exception as e:
            logger.error(f"Error generating answer: {e}")
            state["error_message"] = f"Failed to generate answer: {str(e)}"
            state["answer"] = "I encountered an error while generating the answer."
        
        return state
    
    def _generate_insufficient_response(self, state: AgentState) -> AgentState:
        """Generate response when evidence is insufficient.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with insufficient evidence message
        """
        query = state["query"]
        chunks = state["retrieved_chunks"]
        
        logger.info("Generating insufficient evidence response")
        
        if not chunks:
            answer = (
                "I don't have enough information in the available documents to answer this question. "
                "The documents may not contain relevant information about this topic, or no documents "
                "have been uploaded yet."
            )
        else:
            # Provide context about what was found
            top_relevance = chunks[0].relevance_score
            answer = (
                f"I found some potentially related content, but it doesn't sufficiently address your question. "
                f"The most relevant match has a relevance score of {top_relevance:.2f}, which suggests the "
                f"available documents may not contain detailed information about this specific topic. "
                f"\n\nPlease try rephrasing your question or upload additional documents."
            )
        
        state["answer"] = answer
        state["citations"] = []
        
        return state
    
    def query(
        self,
        question: str,
        document_id: Optional[str] = None
    ) -> RAGResponse:
        """Query the RAG agent with a question.
        
        Args:
            question: User's question
            document_id: Optional document ID to filter by
            
        Returns:
            RAGResponse with answer and citations
        """
        logger.info(f"Processing query: '{question[:50]}...'")
        
        # Initialize state
        initial_state: AgentState = {
            "query": question,
            "document_id": document_id,
            "retrieved_chunks": [],
            "context": "",
            "answer": "",
            "citations": [],
            "has_sufficient_evidence": False,
            "error_message": None
        }
        
        # Run the graph
        try:
            final_state = self.graph.invoke(initial_state)
            
            # Build response
            response = RAGResponse(
                query=question,
                answer=final_state["answer"],
                citations=final_state["citations"],
                has_sufficient_evidence=final_state["has_sufficient_evidence"],
                num_chunks_retrieved=len(final_state["retrieved_chunks"]),
                context_used=final_state.get("context", "")
            )
            
            logger.info(f"Query complete: sufficient_evidence={response.has_sufficient_evidence}")
            return response
            
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return RAGResponse(
                query=question,
                answer=f"An error occurred while processing your question: {str(e)}",
                citations=[],
                has_sufficient_evidence=False,
                num_chunks_retrieved=0,
                context_used=""
            )
