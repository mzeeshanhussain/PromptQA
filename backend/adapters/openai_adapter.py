"""
OpenAI API Adapter

This module provides an adapter for OpenAI's API, supporting models like
GPT-4, GPT-3.5-turbo, and other OpenAI chat models.
"""

from typing import Dict, Any, Optional, List
import time
import httpx
from adapters.base import BaseLLMAdapter


class OpenAIAdapter(BaseLLMAdapter):
    """
    Adapter for OpenAI's API.

    Supports all OpenAI chat models including GPT-4, GPT-3.5-turbo, etc.
    """

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = None,
        organization: Optional[str] = None,
        timeout: float = 120.0,
        max_retries: int = 3,
        **kwargs
    ):
        """
        Initialize OpenAI adapter.

        Args:
            api_key: OpenAI API key
            base_url: Optional custom base URL (default: https://api.openai.com/v1)
            organization: Optional organization ID
            timeout: Request timeout in seconds
            max_retries: Maximum retry attempts
            **kwargs: Additional configuration
        """
        super().__init__(api_key, base_url, timeout, max_retries, **kwargs)
        self.organization = organization

    def get_default_endpoint(self) -> str:
        """Get default OpenAI API endpoint."""
        return "https://api.openai.com/v1/chat/completions"

    def get_headers(self) -> Dict[str, str]:
        """
        Get HTTP headers for OpenAI API requests.

        Returns:
            Dictionary of HTTP headers
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        if self.organization:
            headers["OpenAI-Organization"] = self.organization

        return headers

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
        Format request payload for OpenAI API.

        Args:
            model: Model identifier (e.g., 'gpt-4', 'gpt-3.5-turbo')
            messages: List of message dictionaries with 'role' and 'content'
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens to generate
            top_p: Nucleus sampling parameter (0-1)
            **kwargs: Additional parameters (frequency_penalty, presence_penalty, etc.)

        Returns:
            Formatted request payload dictionary
        """
        payload = {
            "model": model,
            "messages": messages
        }

        # Add optional parameters if provided
        if temperature is not None:
            payload["temperature"] = temperature

        if max_tokens is not None:
            payload["max_tokens"] = max_tokens

        if top_p is not None:
            payload["top_p"] = top_p

        # Add any additional parameters
        supported_params = [
            "frequency_penalty",
            "presence_penalty",
            "stop",
            "logit_bias",
            "user",
            "seed",
            "response_format",
            "tools",
            "tool_choice",
            "n"
        ]

        for param in supported_params:
            if param in kwargs:
                payload[param] = kwargs[param]

        return payload

    def parse_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse OpenAI API response.

        Args:
            response: Raw API response dictionary

        Returns:
            Dictionary containing:
                - response_text: Generated text
                - prompt_tokens: Prompt token count
                - completion_tokens: Completion token count
                - total_tokens: Total token count
                - model_used: Model that was used
                - finish_reason: Why generation stopped
        """
        try:
            choice = response["choices"][0]
            message = choice["message"]
            usage = response.get("usage", {})

            return {
                "response_text": message.get("content", ""),
                "prompt_tokens": usage.get("prompt_tokens", 0),
                "completion_tokens": usage.get("completion_tokens", 0),
                "total_tokens": usage.get("total_tokens", 0),
                "model_used": response.get("model", "unknown"),
                "finish_reason": choice.get("finish_reason", "unknown")
            }
        except (KeyError, IndexError) as e:
            raise Exception(f"Failed to parse OpenAI response: {e}")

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
        Send synchronous request to OpenAI API.

        Args:
            model: Model identifier
            messages: List of message dictionaries
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            top_p: Nucleus sampling parameter
            **kwargs: Additional parameters

        Returns:
            Dictionary with response data and metadata

        Raises:
            Exception: If request fails after retries
        """
        start_time = time.time()

        headers = self.get_headers()
        payload = self.format_request(model, messages, temperature, max_tokens, top_p, **kwargs)
        endpoint = self.get_endpoint()

        with httpx.Client(timeout=self.timeout) as client:
            for attempt in range(self.max_retries):
                try:
                    response = client.post(endpoint, json=payload, headers=headers)
                    response.raise_for_status()

                    latency = time.time() - start_time
                    response_json = response.json()
                    parsed = self.parse_response(response_json)
                    parsed["latency"] = latency
                    parsed["raw_response"] = response_json

                    return parsed

                except httpx.HTTPStatusError as e:
                    error_detail = ""
                    try:
                        error_json = e.response.json()
                        error_detail = error_json.get("error", {}).get("message", str(e))
                    except:
                        error_detail = e.response.text

                    if attempt == self.max_retries - 1:
                        raise Exception(
                            f"OpenAI API error after {self.max_retries} attempts: "
                            f"{e.response.status_code} - {error_detail}"
                        )

                    # Retry on rate limits and server errors
                    if e.response.status_code in [429, 500, 502, 503, 504]:
                        wait_time = 2 ** attempt
                        time.sleep(wait_time)
                        continue

                    raise Exception(f"OpenAI API error: {e.response.status_code} - {error_detail}")

                except httpx.TimeoutException:
                    if attempt == self.max_retries - 1:
                        raise Exception(f"Request timeout after {self.max_retries} attempts")
                    time.sleep(2 ** attempt)

                except Exception as e:
                    if attempt == self.max_retries - 1:
                        raise Exception(f"OpenAI request failed: {str(e)}")
                    time.sleep(2 ** attempt)

        raise Exception("Request failed unexpectedly")

    def validate_model(self, model: str) -> bool:
        """
        Validate if the model is supported.

        Args:
            model: Model identifier

        Returns:
            True if model is valid

        Raises:
            ValueError: If model is not supported
        """
        # Common OpenAI models
        supported_prefixes = [
            "gpt-4",
            "gpt-3.5",
            "gpt-4o",
            "o1-preview",
            "o1-mini"
        ]

        if any(model.startswith(prefix) for prefix in supported_prefixes):
            return True

        # Allow any model (might be a new model)
        return True

    def __repr__(self) -> str:
        """String representation."""
        return f"<OpenAIAdapter(base_url='{self.get_endpoint()}', organization='{self.organization}')>"
