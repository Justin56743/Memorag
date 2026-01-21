"""
Settings - Application configuration.

This module loads and manages application settings from environment variables.
"""

import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Keys
    GEMINI_API_KEY: str = Field(..., description="Google Gemini API key")
    COHERE_API_KEY: Optional[str] = Field(None, description="Cohere API key (optional)")
    
    # Database
    NEON_DATABASE_URL: str = Field(..., description="NeonDB connection string")
    
    # Paths
    FAISS_INDEX_PATH: Path = Field(default=Path("./indexes"), description="Path to FAISS indexes")
    DOCUMENT_STORAGE_PATH: Path = Field(default=Path("./documents"), description="Path to document storage")
    
    # Model Configuration
    LLM_MODEL: str = Field(default="gemini-pro", description="LLM model name")
    EMBEDDING_MODEL: str = Field(default="models/text-embedding-004", description="Embedding model name")
    RERANK_MODEL: str = Field(
        default="cross-encoder/ms-marco-MiniLM-L-12-v2",
        description="Re-ranking model name"
    )
    RERANK_TYPE: str = Field(default="cross-encoder", description="Re-ranking type")
    
    # Chunking Configuration
    CHUNK_SIZE: int = Field(default=512, description="Chunk size in tokens")
    CHUNK_OVERLAP: int = Field(default=50, description="Chunk overlap in tokens")
    CHUNKING_STRATEGY: str = Field(default="sentence", description="Chunking strategy")
    
    # Retrieval Configuration
    TOP_K_RETRIEVAL: int = Field(default=20, description="Top K for initial retrieval")
    TOP_K_RERANK: int = Field(default=5, description="Top K after re-ranking")
    
    # LLM Parameters
    TEMPERATURE: float = Field(default=0.7, description="LLM temperature")
    MAX_TOKENS: Optional[int] = Field(default=None, description="Maximum tokens to generate")
    
    # Agent Configuration
    AGENT_VERBOSE: bool = Field(default=True, description="Enable verbose agent logging")
    
    # Performance
    ENABLE_CACHING: bool = Field(default=True, description="Enable caching")
    CONNECTION_POOL_SIZE: int = Field(default=10, description="Database connection pool size")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Global settings instance
settings = Settings()
