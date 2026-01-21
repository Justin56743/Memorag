"""
Vector Store - Handles FAISS operations.

This module manages FAISS vector store operations including:
- Index creation and loading
- Vector storage
- Similarity search
- Index persistence
"""

from typing import List, Dict, Any, Optional
from pathlib import Path
import faiss
import pickle
from llama_index.vector_stores.faiss import FaissVectorStore
from llama_index.core import StorageContext, VectorStoreIndex, Settings
from llama_index.core.schema import Document
from utils.logger import logger


class VectorStoreManager:
    """
    Manages FAISS vector store operations.
    
    Handles:
    - Index creation and persistence
    - Vector storage and retrieval
    - Similarity search
    - User-specific index management
    """
    
    def __init__(
        self,
        embedding_dimension: int,
        index_path: Optional[Path] = None
    ):
        """
        Initialize the Vector Store Manager.
        
        Args:
            embedding_dimension: Dimension of embedding vectors
            index_path: Optional path to persist index
        """
        self.embedding_dimension = embedding_dimension
        self.index_path = index_path or Path("./indexes")
        self.index_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize FAISS index
        self.faiss_index = faiss.IndexFlatL2(embedding_dimension)
        self.vector_store = FaissVectorStore(faiss_index=self.faiss_index)
        self.storage_context = StorageContext.from_defaults(
            vector_store=self.vector_store
        )
        
        self.current_index: Optional[VectorStoreIndex] = None
        logger.info(f"Initialized VectorStoreManager with dimension: {embedding_dimension}")
    
    def create_index(
        self, 
        documents: List[Document],
        embed_model=None
    ) -> VectorStoreIndex:
        """
        Create a vector store index from documents.
        
        Args:
            documents: List of Document objects
            embed_model: Optional embedding model to use (if None, will use default)
            
        Returns:
            VectorStoreIndex instance
        """
        if not documents:
            raise ValueError("Cannot create index from empty document list")
        
        logger.info(f"Creating index from {len(documents)} documents")
        
        # Create new FAISS index
        self.faiss_index = faiss.IndexFlatL2(self.embedding_dimension)
        self.vector_store = FaissVectorStore(faiss_index=self.faiss_index)
        self.storage_context = StorageContext.from_defaults(
            vector_store=self.vector_store
        )
        
        # Create vector store index with explicit embedding model
        # This prevents LlamaIndex from trying to use OpenAI by default
        if embed_model:
            # Set the global embed_model setting temporarily
            original_embed_model = getattr(Settings, 'embed_model', None)
            Settings.embed_model = embed_model
            try:
                index = VectorStoreIndex.from_documents(
                    documents,
                    storage_context=self.storage_context
                )
            finally:
                # Restore original setting
                if original_embed_model is not None:
                    Settings.embed_model = original_embed_model
                else:
                    Settings.embed_model = None
        else:
            index = VectorStoreIndex.from_documents(
                documents,
                storage_context=self.storage_context
            )
        
        self.current_index = index
        logger.info("Index created successfully")
        return index
    
    def load_index(self, index_path: Path) -> VectorStoreIndex:
        """
        Load an existing index from disk.
        
        Args:
            index_path: Path to the index file
            
        Returns:
            VectorStoreIndex instance
        """
        if not index_path.exists():
            raise FileNotFoundError(f"Index file not found: {index_path}")
        
        logger.info(f"Loading index from {index_path}")
        
        try:
            # Load FAISS index
            faiss_file = index_path / "faiss.index"
            if faiss_file.exists():
                self.faiss_index = faiss.read_index(str(faiss_file))
                self.vector_store = FaissVectorStore(faiss_index=self.faiss_index)
                self.storage_context = StorageContext.from_defaults(
                    vector_store=self.vector_store
                )
            
            # Load vector store index
            index_file = index_path / "index.json"
            if index_file.exists():
                # Note: LlamaIndex doesn't have a direct load method for VectorStoreIndex
                # We'll need to recreate it or use persistence
                # For now, we'll create a new index structure
                logger.warning("Index loading from JSON not fully implemented, creating new index")
                # This would require additional persistence setup
                raise NotImplementedError("Full index loading requires persistence setup")
            
            # If we have the FAISS index, we can at least use it for search
            if self.faiss_index:
                # Create a new index structure (documents would need to be reloaded)
                self.vector_store = FaissVectorStore(faiss_index=self.faiss_index)
                self.storage_context = StorageContext.from_defaults(
                    vector_store=self.vector_store
                )
                # Note: This is a simplified approach - full persistence would require
                # storing document metadata separately
                logger.warning("Loaded FAISS index, but document metadata may be missing")
            
            return self.current_index
            
        except Exception as e:
            logger.error(f"Error loading index: {e}")
            raise
    
    def save_index(self, index_path: Path, index: Optional[VectorStoreIndex] = None) -> bool:
        """
        Save the current index to disk.
        
        Args:
            index_path: Path to save the index
            index: Optional index to save (uses current_index if not provided)
            
        Returns:
            True if successful
        """
        index_to_save = index or self.current_index
        if not index_to_save:
            raise ValueError("No index to save")
        
        index_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Saving index to {index_path}")
        
        try:
            # Save FAISS index
            faiss_file = index_path / "faiss.index"
            faiss.write_index(self.faiss_index, str(faiss_file))
            
            # Save metadata (simplified - full persistence would require more)
            metadata_file = index_path / "metadata.pkl"
            with open(metadata_file, "wb") as f:
                pickle.dump({
                    "embedding_dimension": self.embedding_dimension,
                    "num_vectors": self.faiss_index.ntotal
                }, f)
            
            logger.info("Index saved successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error saving index: {e}")
            return False
    
    def search(
        self,
        query_vector: List[float],
        top_k: int = 20,
        filters: Optional[Dict] = None
    ) -> List[Dict[str, Any]]:
        """
        Perform similarity search.
        
        Args:
            query_vector: Query embedding vector
            top_k: Number of results to return
            filters: Optional metadata filters
            
        Returns:
            List of search results with scores
        """
        if not self.current_index:
            raise ValueError("No index available for search")
        
        # Use the query engine for search
        query_engine = self.current_index.as_query_engine(
            similarity_top_k=top_k
        )
        
        # Convert query vector back to text (simplified - in practice, use embedding directly)
        # This is a limitation - we'd need to store query embeddings differently
        # For now, we'll use the query engine's built-in search
        logger.warning("Direct vector search not fully implemented, use query_engine instead")
        
        # Return empty results - actual search should use query_engine
        return []
    
    def add_documents(
        self,
        index: VectorStoreIndex,
        documents: List[Document]
    ) -> None:
        """
        Add documents to an existing index.
        
        Args:
            index: VectorStoreIndex instance
            documents: List of Document objects to add
        """
        if not documents:
            return
        
        logger.info(f"Adding {len(documents)} documents to index")
        
        # Insert documents into the index
        for doc in documents:
            index.insert(doc)
        
        self.current_index = index
        logger.info("Documents added to index")
    
    def get_query_engine(self, similarity_top_k: int = 20):
        """
        Get a query engine from the current index.
        
        Args:
            similarity_top_k: Number of top results to retrieve
            
        Returns:
            QueryEngine instance
        """
        if not self.current_index:
            raise ValueError("No index available")
        
        return self.current_index.as_query_engine(similarity_top_k=similarity_top_k)