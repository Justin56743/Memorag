"""
Re-Ranker - Implements re-ranking pipeline.

This module provides re-ranking functionality using:
- Cross-encoder models (e.g., cross-encoder/ms-marco-MiniLM-L-12-v2)
- Cohere Rerank API
- LlamaIndex's built-in re-rankers
"""

from typing import List, Dict, Any, Optional
import os
from llama_index.core.postprocessor import SentenceTransformerRerank
from llama_index.postprocessor.cohere_rerank import CohereRerank
from llama_index.core.schema import NodeWithScore, QueryBundle
from utils.logger import logger


class Reranker:
    """
    Handles re-ranking of retrieved documents.
    
    Supports multiple re-ranking strategies:
    - Cross-encoder models
    - Cohere Rerank API
    - LLM-based re-ranking
    """
    
    def __init__(
        self,
        model_type: str = "cross-encoder",
        model_name: str = "cross-encoder/ms-marco-MiniLM-L-12-v2",
        top_n: int = 5
    ):
        """
        Initialize the Reranker.
        
        Args:
            model_type: Type of reranker (cross-encoder, cohere, llm)
            model_name: Model name or identifier
            top_n: Number of top results to return after re-ranking
        """
        self.model_type = model_type
        self.model_name = model_name
        self.top_n = top_n
        self.reranker = self._create_reranker()
    
    def _create_reranker(self):
        """Create reranker based on model type."""
        if self.model_type == "cross-encoder":
            logger.info(f"Initializing cross-encoder reranker: {self.model_name}")
            return SentenceTransformerRerank(
                model=self.model_name,
                top_n=self.top_n
            )
        elif self.model_type == "cohere":
            api_key = os.getenv("COHERE_API_KEY")
            if not api_key:
                raise ValueError("COHERE_API_KEY must be provided for Cohere reranking")
            logger.info("Initializing Cohere reranker")
            return CohereRerank(
                api_key=api_key,
                top_n=self.top_n
            )
        elif self.model_type == "llm":
            # LLM-based reranking would require custom implementation
            logger.warning("LLM-based reranking not implemented, using cross-encoder")
            return SentenceTransformerRerank(
                model=self.model_name,
                top_n=self.top_n
            )
        else:
            logger.warning(f"Unknown reranker type: {self.model_type}, using cross-encoder")
            return SentenceTransformerRerank(
                model=self.model_name,
                top_n=self.top_n
            )
    
    def rerank(
        self,
        query: str,
        documents: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Re-rank documents based on query relevance.
        
        Args:
            query: Query string
            documents: List of document dictionaries with text and metadata
            
        Returns:
            Re-ranked list of documents with updated scores
        """
        if not documents:
            return []
        
        try:
            # Convert documents to NodeWithScore format for reranker
            nodes = []
            for doc in documents:
                from llama_index.core.schema import TextNode
                node = TextNode(
                    text=doc.get("text", doc.get("content", "")),
                    metadata=doc.get("metadata", {})
                )
                score = doc.get("score", 0.0)
                nodes.append(NodeWithScore(node=node, score=score))
            
            # Create query bundle
            query_bundle = QueryBundle(query_str=query)
            
            # Apply reranker
            reranked_nodes = self.reranker.postprocess_nodes(
                nodes=nodes,
                query_bundle=query_bundle
            )
            
            # Convert back to dictionary format
            reranked_docs = []
            for node_with_score in reranked_nodes:
                doc_dict = {
                    "text": node_with_score.node.text,
                    "metadata": node_with_score.node.metadata or {},
                    "score": node_with_score.score
                }
                reranked_docs.append(doc_dict)
            
            logger.info(f"Re-ranked {len(documents)} documents to {len(reranked_docs)} top results")
            return reranked_docs
            
        except Exception as e:
            logger.error(f"Error in reranking: {e}")
            # Return original documents if reranking fails
            return documents
    
    def score_documents(
        self,
        query: str,
        documents: List[Dict[str, Any]]
    ) -> List[float]:
        """
        Score documents for relevance to query.
        
        Args:
            query: Query string
            documents: List of document dictionaries
            
        Returns:
            List of relevance scores
        """
        reranked_docs = self.rerank(query, documents)
        return [doc.get("score", 0.0) for doc in reranked_docs]
    
    def get_reranker(self):
        """
        Get the underlying reranker instance.
        
        Returns:
            Reranker instance
        """
        return self.reranker
