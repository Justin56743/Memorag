"""
LLM Client - Gemini API wrapper.

This module provides a wrapper for Google Gemini API interactions.
"""

from typing import Optional, Dict, Any, List
import os
from utils.logger import logger
import time

# Try different import paths for Gemini
try:
    from llama_index.llms.gemini import Gemini
except ImportError:
    try:
        from llama_index.llms import Gemini
    except ImportError:
        Gemini = None

from llama_index.core.llms import ChatMessage

# Try to import response types
try:
    from llama_index.core.base.llms.types import ChatResponse, CompletionResponse
except ImportError:
    # Fallback: use Any type
    ChatResponse = Any
    CompletionResponse = Any


class LLMClient:
    """
    Wrapper for Google Gemini LLM API.
    
    Handles:
    - LLM initialization
    - Chat completions
    - Streaming responses
    - Error handling and retries
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: str = "gemini-pro",
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ):
        """
        Initialize the LLM Client.
        
        Args:
            api_key: Gemini API key (or from env)
            model_name: Model name to use
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY must be provided")
        
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        # Initialize Gemini LLM
        if Gemini is None:
            raise ImportError(
                "Could not import Gemini from llama_index. "
                "Please ensure llama-index-llms-gemini is installed: "
                "pip install llama-index-llms-gemini"
            )
        
        try:
            self.llm = Gemini(
                api_key=self.api_key,
                model=self.model_name,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
        except TypeError:
            # Try without max_tokens if not supported
            try:
                self.llm = Gemini(
                    api_key=self.api_key,
                    model=self.model_name,
                    temperature=self.temperature
                )
            except Exception as e:
                logger.error(f"Error initializing Gemini LLM: {e}")
                raise
        
        logger.info(f"Initialized LLM Client with model: {self.model_name}")
    
    def chat(
        self,
        messages: List[ChatMessage],
        **kwargs
    ) -> str:
        """
        Generate a chat completion.
        
        Args:
            messages: List of chat messages
            **kwargs: Additional parameters
            
        Returns:
            Generated response text
        """
        try:
            response: ChatResponse = self.llm.chat(messages, **kwargs)
            return response.message.content
        except Exception as e:
            logger.error(f"Error in chat completion: {e}")
            raise
    
    def complete(self, prompt: str, **kwargs) -> str:
        """
        Generate a completion for a prompt.
        
        Args:
            prompt: Input prompt string
            **kwargs: Additional parameters
            
        Returns:
            Generated text
        """
        try:
            response: CompletionResponse = self.llm.complete(prompt, **kwargs)
            return response.text
        except AttributeError as e:
            # Handle RequestOptions or other attribute errors
            if "RequestOptions" in str(e) or "attribute" in str(e).lower():
                logger.warning(f"Version compatibility issue: {e}. Trying alternative approach.")
                # Try using chat instead
                from llama_index.core.llms import ChatMessage
                messages = [ChatMessage(role="user", content=prompt)]
                chat_response = self.chat(messages, **kwargs)
                return chat_response
            raise
        except Exception as e:
            logger.error(f"Error in text completion: {e}")
            raise
    
    def stream(self, prompt: str, **kwargs):
        """
        Stream a completion response.
        
        Args:
            prompt: Input prompt string
            **kwargs: Additional parameters
            
        Yields:
            Chunks of generated text
        """
        try:
            response_gen = self.llm.stream_complete(prompt, **kwargs)
            for response in response_gen:
                yield response.delta
        except Exception as e:
            logger.error(f"Error in streaming: {e}")
            raise
    
    def get_llm(self) -> Gemini:
        """
        Get the underlying LLM instance.
        
        Returns:
            Gemini LLM instance
        """
        return self.llm
