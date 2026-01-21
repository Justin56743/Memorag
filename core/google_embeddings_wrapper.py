"""
Google Embeddings Wrapper - Direct API wrapper.

Fallback wrapper using google-generativeai directly when
LlamaIndex GoogleEmbedding is not available.
"""

from typing import List
import google.generativeai as genai
from utils.logger import logger


class GoogleEmbeddingsDirectWrapper:
    """Direct wrapper for Google Gemini Embeddings API."""
    
    def __init__(self, model_name: str, api_key: str):
        """
        Initialize the wrapper.
        
        Args:
            model_name: Model name (e.g., "models/text-embedding-004")
            api_key: Google API key
        """
        self.model_name = model_name
        genai.configure(api_key=api_key)
        logger.info(f"Initialized Google Embeddings Direct Wrapper: {model_name}")
    
    def get_text_embedding(self, text: str) -> List[float]:
        """Get embedding for a single text."""
        try:
            # Use the correct API for embeddings
            result = genai.embed_content(
                model=self.model_name,
                content=text,
                task_type="retrieval_document"  # or "retrieval_query" for queries
            )
            # The result structure might vary, try different access patterns
            if isinstance(result, dict):
                if 'embedding' in result:
                    return result['embedding']
                elif 'values' in result:
                    return result['values']
            elif hasattr(result, 'embedding'):
                return result.embedding
            else:
                # Try accessing as list
                return list(result) if hasattr(result, '__iter__') else [result]
        except Exception as e:
            # Try without task_type
            try:
                result = genai.embed_content(
                    model=self.model_name,
                    content=text
                )
                if isinstance(result, dict) and 'embedding' in result:
                    return result['embedding']
                return result.get('values', [])
            except Exception as e2:
                logger.error(f"Error getting text embedding: {e}, {e2}")
                raise
    
    def get_text_embedding_batch(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for multiple texts."""
        embeddings = []
        for text in texts:
            embedding = self.get_text_embedding(text)
            embeddings.append(embedding)
        return embeddings
    
    def get_query_embedding(self, query: str) -> List[float]:
        """Get embedding for a query."""
        try:
            # Use query-specific task type if available
            result = genai.embed_content(
                model=self.model_name,
                content=query,
                task_type="retrieval_query"
            )
            if isinstance(result, dict) and 'embedding' in result:
                return result['embedding']
            return result.get('values', [])
        except Exception:
            # Fallback to regular embedding
            return self.get_text_embedding(query)
