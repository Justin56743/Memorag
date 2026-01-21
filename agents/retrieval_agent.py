"""
Retrieval Agent - Handles document search and re-ranking.

This agent manages the retrieval pipeline including:
- Initial semantic search using FAISS
- Re-ranking of results
- Context optimization
"""

from typing import List, Dict, Any, Optional
from llama_index.core import VectorStoreIndex
from llama_index.core.postprocessor import SentenceTransformerRerank
from llama_index.core.schema import NodeWithScore
from core.reranker import Reranker
from core.vector_store import VectorStoreManager
from utils.logger import logger


class RetrievalAgent:
    """
    Agent responsible for document retrieval and re-ranking.
    
    Responsibilities:
    - Perform semantic search using FAISS
    - Apply re-ranking to initial results
    - Return top-k most relevant documents with scores
    """
    
    def __init__(
        self,
        index: VectorStoreIndex,
        reranker: Optional[Reranker] = None,
        top_k_retrieval: int = 20,
        top_k_rerank: int = 5
    ):
        """
        Initialize the Retrieval Agent.
        
        Args:
            index: VectorStoreIndex instance (FAISS-backed)
            reranker: Optional Reranker instance
            top_k_retrieval: Number of initial candidates to retrieve
            top_k_rerank: Number of final results after re-ranking
        """
        self.index = index
        self.reranker = reranker
        self.top_k_retrieval = top_k_retrieval
        self.top_k_rerank = top_k_rerank
        
        # Initialize query engine with re-ranker
        node_postprocessors = []
        if self.reranker:
            node_postprocessors.append(self.reranker.get_reranker())
        
        self.query_engine = self.index.as_query_engine(
            similarity_top_k=self.top_k_retrieval,
            node_postprocessors=node_postprocessors
        )
        
        logger.info(f"Initialized RetrievalAgent (top_k_retrieval={top_k_retrieval}, top_k_rerank={top_k_rerank})")
    
    def retrieve(self, query: str, user_id: int, filters: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents for a query.
        
        Args:
            query: Search query string
            user_id: User identifier for filtering
            filters: Optional metadata filters
            
        Returns:
            List of retrieved documents with relevance scores
        """
        try:
            logger.info(f"Retrieving documents for query: {query[:50]}...")
            
            # Perform initial retrieval using query engine
            response = self.query_engine.retrieve(query)
            
            # Convert to dictionary format
            retrieved_docs = []
            for node_with_score in response:
                doc_dict = {
                    "text": node_with_score.node.text,
                    "metadata": node_with_score.node.metadata or {},
                    "score": node_with_score.score,
                    "node_id": str(node_with_score.node.node_id) if hasattr(node_with_score.node, "node_id") else None
                }
                
                # Filter by user_id if present in metadata
                if user_id and doc_dict["metadata"].get("user_id") != user_id:
                    continue
                
                # Apply additional filters
                if filters:
                    matches = all(
                        doc_dict["metadata"].get(key) == value
                        for key, value in filters.items()
                    )
                    if not matches:
                        continue
                
                retrieved_docs.append(doc_dict)
            
            # Apply re-ranking if available and we have more results than needed
            if self.reranker and len(retrieved_docs) > self.top_k_rerank:
                logger.info(f"Re-ranking {len(retrieved_docs)} documents")
                retrieved_docs = self.reranker.rerank(query, retrieved_docs)
            
            # Return top_k_rerank results
            final_results = retrieved_docs[:self.top_k_rerank]
            
            logger.info(f"Retrieved {len(final_results)} documents")
            return final_results
            
        except Exception as e:
            logger.error(f"Error in retrieval: {e}")
            raise
    
    def hybrid_search(
        self,
        query: str,
        user_id: int,
        filters: Optional[Dict] = None
    ) -> List[Dict[str, Any]]:
        """
        Perform hybrid search combining semantic and keyword search.
        
        Args:
            query: Search query string
            user_id: User identifier
            filters: Optional metadata filters
            
        Returns:
            Combined search results
        """
        # For now, use semantic search only
        # BM25 keyword search would require additional implementation
        logger.info("Hybrid search using semantic search (BM25 not implemented)")
        return self.retrieve(query, user_id, filters)
