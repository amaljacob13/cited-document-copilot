"""ChromaDB manager for vector storage and retrieval."""

import logging
import time
from typing import List, Optional
from pathlib import Path

import chromadb
from chromadb.config import Settings

from .models import DocumentChunk, SearchResult, EmbeddingResult
from .embedding_generator import EmbeddingGenerator

logger = logging.getLogger(__name__)


class ChromaManager:
    """Manages ChromaDB operations for document embeddings.
    
    Handles:
    - Vector storage
    - Similarity search
    - Collection management
    - Embedding generation via Ollama
    """
    
    def __init__(
        self,
        persist_directory: str = "./data/chroma",
        collection_name: str = "document_embeddings",
        ollama_base_url: str = "http://localhost:11434",
        embedding_model: str = "nomic-embed-text"
    ):
        """Initialize ChromaDB manager.
        
        Args:
            persist_directory: Path to persist ChromaDB data
            collection_name: Name of the collection
            ollama_base_url: Ollama API URL
            embedding_model: Model to use for embeddings
        """
        self.persist_directory = persist_directory
        self.collection_name = collection_name
        
        # Ensure persist directory exists
        Path(persist_directory).mkdir(parents=True, exist_ok=True)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Initialize embedding generator
        self.embedding_generator = EmbeddingGenerator(
            ollama_base_url=ollama_base_url,
            model_name=embedding_model
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "Document chunks with page citations"}
        )
        
        logger.info(
            f"ChromaManager initialized: collection='{collection_name}', "
            f"persist_dir='{persist_directory}', "
            f"embedding_model='{embedding_model}'"
        )
    
    def add_chunks(
        self,
        chunks: List[DocumentChunk],
        generate_embeddings: bool = True
    ) -> EmbeddingResult:
        """Add document chunks to ChromaDB.
        
        Args:
            chunks: List of document chunks to add
            generate_embeddings: Whether to generate embeddings (True) or use existing
            
        Returns:
            EmbeddingResult with operation details
        """
        if not chunks:
            return EmbeddingResult(
                success=True,
                chunks_embedded=0,
                processing_time_seconds=0.0
            )
        
        start_time = time.time()
        
        try:
            # Generate embeddings if needed
            if generate_embeddings:
                logger.info(f"Generating embeddings for {len(chunks)} chunks...")
                embed_result = self.embedding_generator.generate_embeddings(chunks)
                
                if not embed_result.success:
                    return embed_result
                
                logger.info(f"Embeddings generated in {embed_result.processing_time_seconds:.2f}s")
            
            # Prepare data for ChromaDB
            ids = []
            documents = []
            metadatas = []
            embeddings = []
            
            for chunk in chunks:
                chunk_id, text, metadata, embedding = chunk.to_chromadb_format()
                ids.append(chunk_id)
                documents.append(text)
                metadatas.append(metadata)
                if embedding:
                    embeddings.append(embedding)
            
            # Add to collection
            if embeddings:
                self.collection.add(
                    ids=ids,
                    documents=documents,
                    metadatas=metadatas,
                    embeddings=embeddings
                )
            else:
                self.collection.add(
                    ids=ids,
                    documents=documents,
                    metadatas=metadatas
                )
            
            processing_time = time.time() - start_time
            
            logger.info(
                f"Added {len(chunks)} chunks to ChromaDB in {processing_time:.2f}s"
            )
            
            return EmbeddingResult(
                success=True,
                chunks_embedded=len(chunks),
                processing_time_seconds=processing_time
            )
            
        except Exception as e:
            logger.error(f"Error adding chunks to ChromaDB: {e}")
            return EmbeddingResult(
                success=False,
                error_message=str(e),
                processing_time_seconds=time.time() - start_time
            )
    
    def search(
        self,
        query: str,
        n_results: int = 5,
        where: Optional[dict] = None
    ) -> List[SearchResult]:
        """Search for relevant chunks using semantic similarity.
        
        Args:
            query: Search query text
            n_results: Number of results to return
            where: Optional metadata filter (e.g., {"document_id": "abc123"})
            
        Returns:
            List of search results with chunks and relevance scores
        """
        try:
            # Generate embedding for query
            query_embedding = self.embedding_generator.generate_query_embedding(query)
            
            if query_embedding is None:
                logger.error("Failed to generate query embedding")
                return []
            
            # Search in ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where,
                include=["documents", "metadatas", "distances"]
            )
            
            # Convert to SearchResult objects
            search_results = []
            
            if results["ids"] and len(results["ids"][0]) > 0:
                for i in range(len(results["ids"][0])):
                    chunk_id = results["ids"][0][i]
                    text = results["documents"][0][i]
                    metadata_dict = results["metadatas"][0][i]
                    distance = results["distances"][0][i]
                    
                    # Reconstruct chunk
                    from .models import ChunkMetadata
                    metadata = ChunkMetadata.from_dict(metadata_dict)
                    
                    chunk = DocumentChunk(
                        chunk_id=chunk_id,
                        text=text,
                        metadata=metadata
                    )
                    
                    search_results.append(SearchResult(
                        chunk=chunk,
                        distance=distance,
                        relevance_score=0.0  # Will be calculated in __post_init__
                    ))
            
            logger.info(f"Search returned {len(search_results)} results")
            return search_results
            
        except Exception as e:
            logger.error(f"Error searching ChromaDB: {e}")
            return []
    
    def get_collection_stats(self) -> dict:
        """Get statistics about the collection.
        
        Returns:
            Dictionary with collection statistics
        """
        try:
            count = self.collection.count()
            
            # Get sample to analyze
            if count > 0:
                sample = self.collection.peek(limit=min(100, count))
                
                # Count unique documents
                unique_docs = set()
                unique_pages = set()
                
                if sample["metadatas"]:
                    for metadata in sample["metadatas"]:
                        unique_docs.add(metadata.get("document_id", ""))
                        doc_id = metadata.get("document_id", "")
                        page_num = metadata.get("page_number", 0)
                        unique_pages.add(f"{doc_id}_{page_num}")
                
                return {
                    "total_chunks": count,
                    "unique_documents": len(unique_docs),
                    "unique_pages": len(unique_pages),
                    "collection_name": self.collection_name,
                }
            else:
                return {
                    "total_chunks": 0,
                    "unique_documents": 0,
                    "unique_pages": 0,
                    "collection_name": self.collection_name,
                }
                
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {
                "total_chunks": 0,
                "error": str(e)
            }
    
    def delete_document(self, document_id: str) -> bool:
        """Delete all chunks for a document.
        
        Args:
            document_id: Document identifier
            
        Returns:
            True if successful
        """
        try:
            self.collection.delete(
                where={"document_id": document_id}
            )
            logger.info(f"Deleted chunks for document: {document_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting document {document_id}: {e}")
            return False
    
    def reset_collection(self) -> bool:
        """Delete all data in the collection.
        
        WARNING: This deletes all stored chunks!
        
        Returns:
            True if successful
        """
        try:
            self.client.delete_collection(self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "Document chunks with page citations"}
            )
            logger.warning(f"Collection '{self.collection_name}' has been reset")
            return True
            
        except Exception as e:
            logger.error(f"Error resetting collection: {e}")
            return False
