"""
Database Models - SQLAlchemy models for NeonDB.

This module defines all database models:
- User
- Conversation
- Message
- Document
- UserPreference
"""

from sqlalchemy import (
    Column, Integer, String, Text, TIMESTAMP, ForeignKey, JSON,
    UniqueConstraint, Index
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime
from typing import Optional, Dict, Any

Base = declarative_base()


class User(Base):
    """User model."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)
    created_at = Column(TIMESTAMP, default=func.current_timestamp())
    
    def __repr__(self):
        return f"<User(id={self.id}, name='{self.name}')>"


class Conversation(Base):
    """Conversation model."""
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(500))
    created_at = Column(TIMESTAMP, default=func.current_timestamp())
    updated_at = Column(TIMESTAMP, default=func.current_timestamp(), onupdate=func.current_timestamp())
    
    def __repr__(self):
        return f"<Conversation(id={self.id}, user_id={self.user_id}, title='{self.title}')>"


class Message(Base):
    """Message model."""
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(50), nullable=False)  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    timestamp = Column(TIMESTAMP, default=func.current_timestamp())
    message_metadata = Column("metadata", JSON)  # Additional metadata as JSONB (column name 'metadata' in DB)
    sources = Column(JSON)  # Source citations as JSONB
    
    def __repr__(self):
        return f"<Message(id={self.id}, conversation_id={self.conversation_id}, role='{self.role}')>"


class Document(Base):
    """Document model."""
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    filename = Column(String(500), nullable=False)
    file_path = Column(Text)
    upload_date = Column(TIMESTAMP, default=func.current_timestamp())
    faiss_index_path = Column(Text)
    document_metadata = Column("metadata", JSON)  # Document metadata as JSONB (column name 'metadata' in DB)
    
    def __repr__(self):
        return f"<Document(id={self.id}, user_id={self.user_id}, filename='{self.filename}')>"


class UserPreference(Base):
    """User preference model."""
    __tablename__ = "user_preferences"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    preference_key = Column(String(100), nullable=False)
    preference_value = Column(JSON, nullable=False)  # Preference value as JSONB
    updated_at = Column(TIMESTAMP, default=func.current_timestamp(), onupdate=func.current_timestamp())
    
    __table_args__ = (
        UniqueConstraint('user_id', 'preference_key', name='uq_user_preference'),
        Index('idx_user_preferences_user_id', 'user_id'),
        Index('idx_user_preferences_key', 'preference_key'),
    )
    
    def __repr__(self):
        return f"<UserPreference(user_id={self.user_id}, key='{self.preference_key}')>"
