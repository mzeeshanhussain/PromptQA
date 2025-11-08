"""
Base Adapter Class for LLM Providers

This module defines the abstract base class that all LLM provider adapters
must implement, ensuring consistent interface across different providers.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
import time
import httpx


class BaseLLMAdapter(ABC):
    """
    Abstract base class for LLM provider adapters.

    All provider-specific adapters (OpenAI, Anthropic, Google, etc.) must
    inherit from this class and implement its abstract methods.
    """

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = None,
        timeout: float = 120.0,
        max_retries: int = 3,
        **kwargs
    ):
        """
        Initialize the adapter.

        Args:
            api_key: API key for the provider
            base_url: Optional custom base URL for API endpoint
            timeout: Request timeout in seconds
            max_retries: Maximum number of retry attempts
            **kwargs: Additional provider-specific configuration
        """
        self.api_key = api_key
        self.base_url = base_url
        self.timeout = timeout
        self.max_retries = max_retries
        self.additional_config = kwargs

    @abstractmethod
    def send_request(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        top_p: Optional[float] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Send a request to the LLM provider and return the response.

        Args:
            model: Model identifier
            messages: List of message dictionaries with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            top_p: Nucleus sampling parameter
            **kwargs: Additional model-specific parameters

        Returns:
            Dictionary containing:
                - response_text: The generated text
                - raw_response: Full API response
                - prompt_tokens: Number of prompt tokens
                - completion_tokens: Number of completion tokens
                - total_tokens: Total tokens used
                - latency: Request latency in seconds
                - model_used: Actual model that was used

        Raises:
            Exception: If request fails after retries
        """
        pass

    @abstractmethod
    def format_request(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        top_p: Optional[float] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Format the request payload for the provider's API.

        Args:
            model: Model identifier
            messages: List of message dictionaries
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            top_p: Nucleus sampling parameter
            **kwargs: Additional parameters

        Returns:
            Dictionary containing the formatted request payload
        """
        pass

    @abstractmethod
    def parse_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse the provider's API response into standardized format.

        Args:
            response: Raw API response

        Returns:
            Dictionary containing:
                - response_text: The generated text
                - prompt_tokens: Number of prompt tokens
                - completion_tokens: Number of completion tokens
                - total_tokens: Total tokens used
                - model_used: Actual model that was used
                - finish_reason: Why the generation stopped
        """
        pass

    @abstractmethod
    def get_headers(self) -> Dict[str, str]:
        """
        Get HTTP headers for API requests.

        Returns:
            Dictionary of HTTP headers
        """
        pass

    def get_endpoint(self) -> str:
        """
        Get the API endpoint URL.

        Returns:
            API endpoint URL string
        """
        if self.base_url:
            return self.base_url
        return self.get_default_endpoint()

    @abstractmethod
    def get_default_endpoint(self) -> str:
        """
        Get the default API endpoint URL for this provider.

        Returns:
            Default API endpoint URL string
        """
        pass

    def prepare_messages(
        self,
        system_prompt: Optional[str] = None,
        global_prompt: Optional[str] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        user_prompt: str = ""
    ) -> List[Dict[str, str]]:
        """
        Prepare message list from various prompt components.

        Args:
            system_prompt: System-level instructions
            global_prompt: Global context or instructions
            conversation_history: Previous conversation messages
            user_prompt: The actual user prompt

        Returns:
            List of message dictionaries with 'role' and 'content'
        """
        messages = []

        # Add system prompt if provided
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        # Add global prompt as system message or first user message
        if global_prompt:
            if not system_prompt:
                messages.append({"role": "system", "content": global_prompt})
            else:
                # Append to system prompt
                messages[0]["content"] += f"\n\n{global_prompt}"

        # Add conversation history
        if conversation_history:
            messages.extend(conversation_history)

        # Add current user prompt
        if user_prompt:
            messages.append({"role": "user", "content": user_prompt})

        return messages

    async def send_request_async(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        top_p: Optional[float] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Send an async request to the LLM provider.

        Args:
            model: Model identifier
            messages: List of message dictionaries
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            top_p: Nucleus sampling parameter
            **kwargs: Additional parameters

        Returns:
            Dictionary with response data (same format as send_request)
        """
        start_time = time.time()

        headers = self.get_headers()
        payload = self.format_request(model, messages, temperature, max_tokens, top_p, **kwargs)
        endpoint = self.get_endpoint()

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for attempt in range(self.max_retries):
                try:
                    response = await client.post(endpoint, json=payload, headers=headers)
                    response.raise_for_status()

                    latency = time.time() - start_time
                    parsed = self.parse_response(response.json())
                    parsed["latency"] = latency
                    parsed["raw_response"] = response.json()

                    return parsed

                except httpx.HTTPStatusError as e:
                    if attempt == self.max_retries - 1:
                        raise Exception(f"HTTP error after {self.max_retries} attempts: {e}")
                    if e.response.status_code >= 500:
                        # Retry on server errors
                        time.sleep(2 ** attempt)  # Exponential backoff
                        continue
                    raise Exception(f"HTTP error: {e.response.status_code} - {e.response.text}")

                except Exception as e:
                    if attempt == self.max_retries - 1:
                        raise Exception(f"Request failed after {self.max_retries} attempts: {str(e)}")
                    time.sleep(2 ** attempt)

        raise Exception("Request failed unexpectedly")

    def validate_config(self) -> bool:
        """
        Validate the adapter configuration.

        Returns:
            True if configuration is valid

        Raises:
            ValueError: If configuration is invalid
        """
        if not self.api_key:
            raise ValueError("API key is required")
        return True

    def __repr__(self) -> str:
        """String representation of the adapter."""
        return f"<{self.__class__.__name__}(base_url='{self.base_url or self.get_default_endpoint()}')>"
