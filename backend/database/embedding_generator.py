"""Embedding generation using Ollama."""

import logging
import time
from typing import List, Optional

import ollama

from .models import DocumentChunk, EmbeddingResult

logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """Generates embeddings using Ollama's embedding models.
    
    Uses local Ollama instance to generate embeddings without
    sending data to external services.
    """
    
    def __init__(
        self,
        ollama_base_url: str = "http://localhost:11434",
        model_name: str = "nomic-embed-text"
    ):
        """Initialize embedding generator.
        
        Args:
            ollama_base_url: Ollama API URL
            model_name: Embedding model name
        """
        self.ollama_base_url = ollama_base_url
        self.model_name = model_name
        
        # Initialize Ollama client
        self.client = ollama.Client(host=ollama_base_url)
        
        logger.info(
            f"EmbeddingGenerator initialized: model='{model_name}', "
            f"url='{ollama_base_url}'"
        )
    
    def generate_embeddings(
        self,
        chunks: List[DocumentChunk],
        batch_size: int = 10
    ) -> EmbeddingResult:
        """Generate embeddings for a list of chunks.
        
        Args:
            chunks: Document chunks to embed
            batch_size: Number of chunks to process at once
            
        Returns:
            EmbeddingResult with success status and timing
        """
        if not chunks:
            return EmbeddingResult(
                success=True,
                chunks_embedded=0,
                processing_time_seconds=0.0
            )
        
        start_time = time.time()
        
        try:
            # Process in batches for better performance
            for i in range(0, len(chunks), batch_size):
                batch = chunks[i:i + batch_size]
                
                for chunk in batch:
                    if chunk.embedding is None:  # Skip if already embedded
                        try:
                            embedding = self._generate_embedding(chunk.text)
                            chunk.embedding = embedding
                            
                        except Exception as e:
                            logger.error(f"Error embedding chunk {chunk.chunk_id}: {e}")
                            return EmbeddingResult(
                                success=False,
                                chunks_embedded=i,
                                error_message=f"Embedding failed: {str(e)}",
                                processing_time_seconds=time.time() - start_time
                            )
                
                # Log progress
                if (i + batch_size) % 50 == 0:
                    logger.info(f"Embedded {min(i + batch_size, len(chunks))}/{len(chunks)} chunks")
            
            processing_time = time.time() - start_time
            
            logger.info(
                f"Generated embeddings for {len(chunks)} chunks in {processing_time:.2f}s "
                f"({len(chunks)/processing_time:.1f} chunks/sec)"
            )
            
            return EmbeddingResult(
                success=True,
                chunks_embedded=len(chunks),
                processing_time_seconds=processing_time
            )
            
        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            return EmbeddingResult(
                success=False,
                error_message=str(e),
                processing_time_seconds=time.time() - start_time
            )
    
    def generate_query_embedding(self, query: str) -> Optional[List[float]]:
        """Generate embedding for a search query.
        
        Args:
            query: Query text
            
        Returns:
            Embedding vector or None if failed
        """
        try:
            return self._generate_embedding(query)
        except Exception as e:
            logger.error(f"Error generating query embedding: {e}")
            return None
    
    def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text using Ollama.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector
        """
        try:
            response = self.client.embeddings(
                model=self.model_name,
                prompt=text
            )
            
            return response["embedding"]
            
        except Exception as e:
            logger.error(f"Ollama embedding error: {e}")
            raise
    
    def test_connection(self) -> bool:
        """Test connection to Ollama and embedding model.
        
        Returns:
            True if connection successful
        """
        try:
            # Try to generate a test embedding
            test_embedding = self._generate_embedding("test")
            
            if test_embedding and len(test_embedding) > 0:
                logger.info(
                    f"Ollama connection successful. "
                    f"Embedding dimension: {len(test_embedding)}"
                )
                return True
            else:
                logger.error("Ollama returned empty embedding")
                return False
                
        except Exception as e:
            logger.error(f"Ollama connection test failed: {e}")
            return False
