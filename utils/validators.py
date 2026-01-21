"""
Validators - Input validation functions.

This module provides validation functions for user inputs.
"""

from typing import List, Optional
from pathlib import Path


def validate_file_type(file_path: Path, allowed_types: List[str]) -> bool:
    """
    Validate file type.
    
    Args:
        file_path: Path to file
        allowed_types: List of allowed file extensions
        
    Returns:
        True if file type is allowed
    """
    extension = file_path.suffix.lower()
    return extension in [ext.lower() for ext in allowed_types]


def validate_query(query: str, min_length: int = 1, max_length: int = 2000) -> bool:
    """
    Validate user query.
    
    Args:
        query: Query string
        min_length: Minimum query length
        max_length: Maximum query length
        
    Returns:
        True if query is valid
    """
    if not query or not isinstance(query, str):
        return False
    query = query.strip()
    return min_length <= len(query) <= max_length


def validate_user_id(user_id: Optional[int]) -> bool:
    """
    Validate user ID.
    
    Args:
        user_id: User identifier
        
    Returns:
        True if user ID is valid
    """
    return user_id is not None and isinstance(user_id, int) and user_id > 0


def sanitize_input(text: str) -> str:
    """
    Sanitize user input to prevent injection attacks.
    
    Args:
        text: Input text
        
    Returns:
        Sanitized text
    """
    # TODO: Implement input sanitization
    # Remove potentially dangerous characters
    # Escape SQL injection attempts
    # etc.
    return text.strip()
