"""
Utility Tools - Helper tools for agents.

This module provides utility tools for various agent operations.
"""

from llama_index.core.tools import FunctionTool
from typing import Dict, Any


def create_query_classification_tool(
    name: str = "classify_query",
    description: str = "Classify query type (factual, conversational, multi-hop)"
) -> FunctionTool:
    """
    Create a tool for query classification.
    
    Args:
        name: Tool name
        description: Tool description
        
    Returns:
        FunctionTool instance
    """
    # TODO: Implement query classification function
    pass


def create_query_expansion_tool(
    name: str = "expand_query",
    description: str = "Expand query with related terms and synonyms"
) -> FunctionTool:
    """
    Create a tool for query expansion.
    
    Args:
        name: Tool name
        description: Tool description
        
    Returns:
        FunctionTool instance
    """
    # TODO: Implement query expansion function
    pass


def create_followup_question_tool(
    name: str = "generate_followup_questions",
    description: str = "Generate follow-up questions based on the response"
) -> FunctionTool:
    """
    Create a tool for generating follow-up questions.
    
    Args:
        name: Tool name
        description: Tool description
        
    Returns:
        FunctionTool instance
    """
    # TODO: Implement follow-up question generation
    pass
