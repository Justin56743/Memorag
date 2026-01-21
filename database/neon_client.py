"""
Neon Client - Manages NeonDB (Postgres) connections.

This module handles:
- Database connection management
- Connection pooling
- Schema initialization
- Async operations
"""

import os
from typing import Optional
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from database.models import Base


class NeonClient:
    """
    Manages NeonDB (Postgres) connections.
    
    Handles:
    - Connection pooling
- Schema initialization
    - Session management
    - Async operations
    """
    
    def __init__(self, database_url: Optional[str] = None, pool_size: int = 10):
        """
        Initialize the Neon Client.
        
        Args:
            database_url: NeonDB connection string (or from env)
            pool_size: Connection pool size
        """
        self.database_url = database_url or os.getenv("NEON_DATABASE_URL")
        if not self.database_url:
            raise ValueError("NEON_DATABASE_URL must be provided")
        
        # Create engine with connection pooling
        self.engine = create_engine(
            self.database_url,
            poolclass=QueuePool,
            pool_size=pool_size,
            max_overflow=20,
            pool_pre_ping=True,  # Verify connections before using
            echo=False  # Set to True for SQL query logging
        )
        self.SessionLocal = sessionmaker(
            bind=self.engine,
            autocommit=False,
            autoflush=False
        )
    
    def initialize_schema(self) -> bool:
        """
        Initialize database schema (create tables).
        
        Returns:
            True if successful
        """
        try:
            Base.metadata.create_all(bind=self.engine)
            return True
        except Exception as e:
            print(f"Error initializing schema: {e}")
            return False
    
    def get_session(self) -> Session:
        """
        Get a database session.
        
        Returns:
            Database session
        """
        return self.SessionLocal()
    
    def test_connection(self) -> bool:
        """
        Test database connection.
        
        Returns:
            True if connection is successful
        """
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("SELECT 1"))
                return result.scalar() == 1
        except Exception as e:
            print(f"Connection test failed: {e}")
            return False
    
    def close(self):
        """Close database connections."""
        if self.engine:
            self.engine.dispose()
