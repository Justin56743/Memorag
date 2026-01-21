"""
Embeddings - Handles embedding generation.

This module provides embedding generation using Google Gemini Embeddings
or text-embedding-004.
"""

from typing import List, Optional
import os
from utils.logger import logger
from core.google_embeddings_wrapper import GoogleEmbeddingsDirectWrapper

# Try different import paths for GoogleEmbedding
GoogleEmbedding = None
try:
    from llama_index.embeddings.google import GoogleEmbedding
except ImportError:
    try:
        from llama_index.embeddings import GoogleEmbedding
    except ImportError:
        try:
            from llama_index.embeddings.google.base import GoogleEmbedding
        except ImportError:
            # Will use direct wrapper instead
            pass


class EmbeddingGenerator:
    """
    Handles embedding generation for documents and queries.
    
    Uses Google Gemini Embeddings or text-embedding-004.
    """
    
    def __init__(self, model_name: str = "models/text-embedding-004", api_key: Optional[str] = None):
        """
        Initialize the Embedding Generator.
        
        Args:
            model_name: Name of the embedding model to use
            api_key: Optional API key (or from env)
        """
        self.model_name = model_name
        api_key = api_key or os.getenv("GEMINI_API_KEY")
        
        if not api_key:
            raise ValueError("GEMINI_API_KEY must be provided")
        
        # Initialize embedding model
        if GoogleEmbedding is None:
            # Use direct wrapper as fallback
            logger.info("Using direct Google Embeddings API wrapper (LlamaIndex GoogleEmbedding not available)")
            self.embedding_model = GoogleEmbeddingsDirectWrapper(
                model_name=model_name,
                api_key=api_key
            )
            self._use_direct_api = True
        else:
            try:
                self.embedding_model = GoogleEmbedding(
                    model_name=model_name,
                    api_key=api_key
                )
                self._use_direct_api = False
            except Exception as e:
                logger.warning(f"Failed to initialize LlamaIndex GoogleEmbedding: {e}, using direct wrapper")
                self.embedding_model = GoogleEmbeddingsDirectWrapper(
                    model_name=model_name,
                    api_key=api_key
                )
                self._use_direct_api = True
        
        # Get embedding dimension (text-embedding-004 has 768 dimensions)
        self._dimension = self._get_dimension()
        logger.info(f"Initialized Embedding Generator with model: {model_name}, dimension: {self._dimension}")
    
    def _get_dimension(self) -> int:
        """Get embedding dimension by testing with a sample text."""
        try:
            # Both wrappers have the same interface
            test_embedding = self.embedding_model.get_text_embedding("test")
            return len(test_embedding)
        except Exception as e:
            logger.warning(f"Could not determine embedding dimension: {e}, defaulting to 768")
            return 768  # Default for text-embedding-004
    
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts.
        
        Args:
            texts: List of text strings
            
        Returns:
            List of embedding vectors
        """
        try:
            # Both wrappers have the same interface
            embeddings = self.embedding_model.get_text_embedding_batch(texts)
            return embeddings
        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            raise
    
    def generate_query_embedding(self, query: str) -> List[float]:
        """
        Generate embedding for a query.
        
        Args:
            query: Query string
            
        Returns:
            Embedding vector
        """
        try:
            # Both wrappers have the same interface
            embedding = self.embedding_model.get_query_embedding(query)
            return embedding
        except Exception as e:
            logger.error(f"Error generating query embedding: {e}")
            raise
    
    def get_embedding_dimension(self) -> int:
        """
        Get the dimension of embeddings.
        
        Returns:
            Embedding dimension
        """
        return self._dimension
    
    def get_embedding_model(self):
        """
        Get the underlying embedding model.
        
        Returns:
            Embedding model instance or None if using direct API
        """
        return self.embedding_model
