"""
Document Processor - Handles document ingestion and processing.

This module processes various document formats and prepares them
for indexing with chunking strategies and metadata extraction.
"""

from typing import List, Dict, Any, Optional
from pathlib import Path
from llama_index.core import Document
from llama_index.core.node_parser import (
    SentenceSplitter,
    SemanticSplitterNodeParser,
    TokenTextSplitter
)
from llama_index.core.readers import SimpleDirectoryReader
from llama_index.readers.file import PDFReader, DocxReader, CSVReader
from llama_index.readers.file.markdown import MarkdownReader
from utils.logger import logger
import json


class DocumentProcessor:
    """
    Handles document processing and chunking.
    
    Supports formats: PDF, DOCX, TXT, MD, CSV
    Chunking strategies: Sentence, Semantic, Token-based
    """
    
    def __init__(
        self,
        chunk_size: int = 512,
        chunk_overlap: int = 50,
        chunking_strategy: str = "sentence"
    ):
        """
        Initialize the Document Processor.
        
        Args:
            chunk_size: Size of chunks in tokens/characters
            chunk_overlap: Overlap between chunks
            chunking_strategy: Strategy to use (sentence, semantic, token)
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.chunking_strategy = chunking_strategy
        self.node_parser = self._create_node_parser()
    
    def _create_node_parser(self):
        """Create node parser based on chunking strategy."""
        if self.chunking_strategy == "sentence":
            return SentenceSplitter(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap
            )
        elif self.chunking_strategy == "semantic":
            # Semantic splitter requires embeddings - will be set up later
            return SentenceSplitter(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap
            )
        elif self.chunking_strategy == "token":
            return TokenTextSplitter(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap
            )
        else:
            logger.warning(f"Unknown chunking strategy: {self.chunking_strategy}, using sentence splitter")
            return SentenceSplitter(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap
            )
    
    def load_document(self, file_path: Path, user_id: int) -> List[Document]:
        """
        Load and parse a document file.
        
        Args:
            file_path: Path to the document file
            user_id: User identifier for metadata
            
        Returns:
            List of Document objects
        """
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_extension = file_path.suffix.lower()
        logger.info(f"Loading document: {file_path.name} (type: {file_extension})")
        
        # Load document based on file type
        documents = []
        try:
            if file_extension == ".pdf":
                reader = PDFReader()
                documents = reader.load_data(file_path)
            elif file_extension in [".docx", ".doc"]:
                reader = DocxReader()
                documents = reader.load_data(file_path)
            elif file_extension == ".csv":
                reader = CSVReader()
                documents = reader.load_data(file_path)
            elif file_extension in [".md", ".markdown"]:
                reader = MarkdownReader()
                documents = reader.load_data(file_path)
            elif file_extension in [".txt", ".text"]:
                # Simple text file
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                documents = [Document(text=content)]
            else:
                # Try as plain text
                logger.warning(f"Unknown file type {file_extension}, treating as text")
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                documents = [Document(text=content)]
            
            # Add metadata to all documents
            for doc in documents:
                doc.metadata = doc.metadata or {}
                doc.metadata.update({
                    "file_name": file_path.name,
                    "file_path": str(file_path),
                    "file_type": file_extension,
                    "user_id": user_id
                })
            
            logger.info(f"Loaded {len(documents)} document(s) from {file_path.name}")
            return documents
            
        except Exception as e:
            logger.error(f"Error loading document {file_path}: {e}")
            raise
    
    def process_documents(
        self,
        file_paths: List[Path],
        user_id: int
    ) -> List[Document]:
        """
        Process multiple documents.
        
        Args:
            file_paths: List of file paths
            user_id: User identifier
            
        Returns:
            List of processed Document objects
        """
        all_documents = []
        for file_path in file_paths:
            try:
                documents = self.load_document(file_path, user_id)
                all_documents.extend(documents)
            except Exception as e:
                logger.error(f"Failed to process {file_path}: {e}")
                continue
        
        # Chunk all documents
        chunked_documents = self.chunk_documents(all_documents)
        return chunked_documents
    
    def extract_metadata(self, document: Document) -> Dict[str, Any]:
        """
        Extract metadata from a document.
        
        Args:
            document: Document object
            
        Returns:
            Dictionary with extracted metadata
        """
        metadata = document.metadata or {}
        
        # Extract basic metadata
        extracted = {
            "file_name": metadata.get("file_name", "unknown"),
            "file_type": metadata.get("file_type", "unknown"),
            "user_id": metadata.get("user_id"),
            "text_length": len(document.text),
            "chunk_id": metadata.get("chunk_id"),
        }
        
        # Add any additional metadata from the document
        if "page_label" in metadata:
            extracted["page"] = metadata["page_label"]
        if "file_path" in metadata:
            extracted["file_path"] = metadata["file_path"]
        
        return extracted
    
    def chunk_documents(self, documents: List[Document]) -> List[Document]:
        """
        Chunk documents into smaller pieces.
        
        Args:
            documents: List of Document objects
            
        Returns:
            List of chunked Document objects (nodes)
        """
        if not documents:
            return []
        
        # Parse documents into nodes
        nodes = self.node_parser.get_nodes_from_documents(documents)
        
        # Convert nodes back to Document objects with chunk metadata
        chunked_documents = []
        for idx, node in enumerate(nodes):
            doc = Document(
                text=node.text,
                metadata=node.metadata or {}
            )
            doc.metadata["chunk_id"] = idx
            doc.metadata["chunk_index"] = idx
            if hasattr(node, "node_id"):
                doc.metadata["node_id"] = str(node.node_id)
            chunked_documents.append(doc)
        
        logger.info(f"Chunked {len(documents)} document(s) into {len(chunked_documents)} chunks")
        return chunked_documents
