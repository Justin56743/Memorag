"""
Database Manager - Handles all database operations.

This module provides high-level database operations for:
- User management
- Conversation management
- Message storage and retrieval
- Document metadata management
- User preferences
"""

from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc
from database.models import User, Conversation, Message, Document, UserPreference
from database.neon_client import NeonClient


class DatabaseManager:
    """
    Manages all database operations.
    
    Provides methods for:
    - User CRUD operations
    - Conversation management
    - Message storage and retrieval
    - Document metadata operations
    - User preference management
    """
    
    def __init__(self, neon_client: NeonClient):
        """
        Initialize the Database Manager.
        
        Args:
            neon_client: NeonClient instance
        """
        self.neon_client = neon_client
    
    def get_session(self) -> Session:
        """Get a database session."""
        return self.neon_client.get_session()
    
    # User operations
    def create_user(self, name: str) -> int:
        """
        Create a new user.
        
        Args:
            name: User name
            
        Returns:
            User ID
        """
        session = self.get_session()
        try:
            # Check if user already exists
            existing_user = session.query(User).filter(User.name == name).first()
            if existing_user:
                return existing_user.id
            
            new_user = User(name=name)
            session.add(new_user)
            session.commit()
            session.refresh(new_user)
            return new_user.id
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_user(self, user_id: int) -> Optional[User]:
        """
        Get user by ID.
        
        Args:
            user_id: User identifier
            
        Returns:
            User object or None
        """
        session = self.get_session()
        try:
            return session.query(User).filter(User.id == user_id).first()
        finally:
            session.close()
    
    def get_user_by_name(self, name: str) -> Optional[User]:
        """
        Get user by name.
        
        Args:
            name: User name
            
        Returns:
            User object or None
        """
        session = self.get_session()
        try:
            return session.query(User).filter(User.name == name).first()
        finally:
            session.close()
    
    # Conversation operations
    def create_conversation(self, user_id: int, title: Optional[str] = None) -> int:
        """
        Create a new conversation.
        
        Args:
            user_id: User identifier
            title: Optional conversation title
            
        Returns:
            Conversation ID
        """
        session = self.get_session()
        try:
            new_conversation = Conversation(user_id=user_id, title=title)
            session.add(new_conversation)
            session.commit()
            session.refresh(new_conversation)
            return new_conversation.id
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_conversation(self, conversation_id: int) -> Optional[Conversation]:
        """
        Get conversation by ID.
        
        Args:
            conversation_id: Conversation identifier
            
        Returns:
            Conversation object or None
        """
        session = self.get_session()
        try:
            return session.query(Conversation).filter(Conversation.id == conversation_id).first()
        finally:
            session.close()
    
    def get_user_conversations(self, user_id: int) -> List[Conversation]:
        """
        Get all conversations for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            List of Conversation objects
        """
        session = self.get_session()
        try:
            return session.query(Conversation).filter(
                Conversation.user_id == user_id
            ).order_by(desc(Conversation.updated_at)).all()
        finally:
            session.close()
    
    # Message operations
    def add_message(
        self,
        conversation_id: int,
        role: str,
        content: str,
        metadata: Optional[Dict] = None,
        sources: Optional[List[Dict]] = None
    ) -> int:
        """
        Add a message to a conversation.
        
        Args:
            conversation_id: Conversation identifier
            role: Message role ('user' or 'assistant')
            content: Message content
            metadata: Optional metadata dictionary
            sources: Optional source citations
            
        Returns:
            Message ID
        """
        session = self.get_session()
        try:
            new_message = Message(
                conversation_id=conversation_id,
                role=role,
                content=content,
                message_metadata=metadata,
                sources=sources
            )
            session.add(new_message)
            
            # Update conversation updated_at timestamp
            conversation = session.query(Conversation).filter(
                Conversation.id == conversation_id
            ).first()
            if conversation:
                from sqlalchemy.sql import func
                conversation.updated_at = func.current_timestamp()
            
            session.commit()
            session.refresh(new_message)
            return new_message.id
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_conversation_messages(
        self,
        conversation_id: int,
        limit: int = 50
    ) -> List[Message]:
        """
        Get messages for a conversation.
        
        Args:
            conversation_id: Conversation identifier
            limit: Maximum number of messages
            
        Returns:
            List of Message objects
        """
        session = self.get_session()
        try:
            return session.query(Message).filter(
                Message.conversation_id == conversation_id
            ).order_by(Message.timestamp).limit(limit).all()
        finally:
            session.close()
    
    # Document operations
    def add_document(
        self,
        user_id: int,
        filename: str,
        file_path: Optional[str] = None,
        faiss_index_path: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> int:
        """
        Add document metadata.
        
        Args:
            user_id: User identifier
            filename: Document filename
            file_path: Path to document file
            faiss_index_path: Path to FAISS index
            metadata: Document metadata
            
        Returns:
            Document ID
        """
        session = self.get_session()
        try:
            new_document = Document(
                user_id=user_id,
                filename=filename,
                file_path=file_path,
                faiss_index_path=faiss_index_path,
                document_metadata=metadata
            )
            session.add(new_document)
            session.commit()
            session.refresh(new_document)
            return new_document.id
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_user_documents(self, user_id: int) -> List[Document]:
        """
        Get all documents for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            List of Document objects
        """
        session = self.get_session()
        try:
            return session.query(Document).filter(
                Document.user_id == user_id
            ).order_by(desc(Document.upload_date)).all()
        finally:
            session.close()
    
    def get_document(self, document_id: int) -> Optional[Document]:
        """
        Get document by ID.
        
        Args:
            document_id: Document identifier
            
        Returns:
            Document object or None
        """
        session = self.get_session()
        try:
            return session.query(Document).filter(Document.id == document_id).first()
        finally:
            session.close()
    
    # User preference operations
    def set_user_preference(
        self,
        user_id: int,
        preference_key: str,
        preference_value: Any
    ) -> bool:
        """
        Set or update a user preference.
        
        Args:
            user_id: User identifier
            preference_key: Preference key
            preference_value: Preference value (will be stored as JSONB)
            
        Returns:
            True if successful
        """
        session = self.get_session()
        try:
            # Check if preference exists
            existing = session.query(UserPreference).filter(
                UserPreference.user_id == user_id,
                UserPreference.preference_key == preference_key
            ).first()
            
            if existing:
                existing.preference_value = preference_value
            else:
                new_preference = UserPreference(
                    user_id=user_id,
                    preference_key=preference_key,
                    preference_value=preference_value
                )
                session.add(new_preference)
            
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_user_preference(
        self,
        user_id: int,
        preference_key: str
    ) -> Optional[Any]:
        """
        Get a user preference.
        
        Args:
            user_id: User identifier
            preference_key: Preference key
            
        Returns:
            Preference value or None
        """
        session = self.get_session()
        try:
            preference = session.query(UserPreference).filter(
                UserPreference.user_id == user_id,
                UserPreference.preference_key == preference_key
            ).first()
            
            return preference.preference_value if preference else None
        finally:
            session.close()
    
    def get_user_preferences(self, user_id: int) -> Dict[str, Any]:
        """
        Get all preferences for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            Dictionary of preferences
        """
        session = self.get_session()
        try:
            preferences = session.query(UserPreference).filter(
                UserPreference.user_id == user_id
            ).all()
            
            return {pref.preference_key: pref.preference_value for pref in preferences}
        finally:
            session.close()
