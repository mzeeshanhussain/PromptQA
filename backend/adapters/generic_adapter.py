"""
Generic OpenAI-Compatible API Adapter

This module provides a generic adapter for OpenAI-compatible APIs such as
OpenRouter, Together AI, Fireworks AI, and other providers that use the
OpenAI API format.
"""

from typing import Dict, Any, Optional, List
import time
import httpx
from adapters.base import BaseLLMAdapter


class GenericAdapter(BaseLLMAdapter):
    """
    Generic adapter for OpenAI-compatible APIs.

    This adapter can be used with any API that follows the OpenAI format,
    including OpenRouter, Together AI, Fireworks AI, and others.
    """

    def __init__(
        self,
        api_key: str,
        base_url: str,
        timeout: float = 120.0,
        max_retries: int = 3,
        additional_headers: Optional[Dict[str, str]] = None,
        **kwargs
    ):
        """
        Initialize generic adapter.

        Args:
            api_key: API key for the provider
            base_url: Base URL for the API endpoint (required)
            timeout: Request timeout in seconds
            max_retries: Maximum retry attempts
            additional_headers: Additional HTTP headers to include
            **kwargs: Additional configuration
        """
        super().__init__(api_key, base_url, timeout, max_retries, **kwargs)
        self.additional_headers = additional_headers or {}

    def get_default_endpoint(self) -> str:
        """
        Get default endpoint (must be provided via base_url).

        Raises:
            ValueError: If base_url is not provided
        """
        if not self.base_url:
            raise ValueError("base_url is required for GenericAdapter")
        return self.base_url

    def get_headers(self) -> Dict[str, str]:
        """
        Get HTTP headers for API requests.

        Returns:
            Dictionary of HTTP headers
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        # Add any additional headers
        headers.update(self.additional_headers)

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
        Format request payload in OpenAI-compatible format.

        Args:
            model: Model identifier
            messages: List of message dictionaries with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            top_p: Nucleus sampling parameter
            **kwargs: Additional provider-specific parameters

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
        # Common parameters across OpenAI-compatible APIs
        supported_params = [
            "frequency_penalty",
            "presence_penalty",
            "stop",
            "stream",
            "n",
            "logit_bias",
            "user",
            "seed",
            "response_format",
            "tools",
            "tool_choice",
            "top_k",
            "repetition_penalty",
            "min_p"
        ]

        for param in supported_params:
            if param in kwargs:
                payload[param] = kwargs[param]

        # Include any other custom parameters
        for key, value in kwargs.items():
            if key not in supported_params and key not in payload:
                payload[key] = value

        return payload

    def parse_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse OpenAI-compatible API response.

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
            # Most OpenAI-compatible APIs follow the same format
            choice = response["choices"][0]
            message = choice.get("message", {})
            usage = response.get("usage", {})

            # Handle both 'message' and 'text' fields (some APIs use 'text')
            response_text = message.get("content", "") or choice.get("text", "")

            return {
                "response_text": response_text,
                "prompt_tokens": usage.get("prompt_tokens", 0),
                "completion_tokens": usage.get("completion_tokens", 0),
                "total_tokens": usage.get("total_tokens", 0),
                "model_used": response.get("model", "unknown"),
                "finish_reason": choice.get("finish_reason", "unknown")
            }
        except (KeyError, IndexError) as e:
            raise Exception(f"Failed to parse API response: {e}. Response: {response}")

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
        Send synchronous request to the API.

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
                        # Try different error message formats
                        if "error" in error_json:
                            if isinstance(error_json["error"], dict):
                                error_detail = error_json["error"].get("message", str(e))
                            else:
                                error_detail = str(error_json["error"])
                        else:
                            error_detail = error_json.get("message", str(e))
                    except:
                        error_detail = e.response.text

                    if attempt == self.max_retries - 1:
                        raise Exception(
                            f"API error after {self.max_retries} attempts: "
                            f"{e.response.status_code} - {error_detail}"
                        )

                    # Retry on rate limits and server errors
                    if e.response.status_code in [429, 500, 502, 503, 504]:
                        wait_time = 2 ** attempt
                        time.sleep(wait_time)
                        continue

                    raise Exception(f"API error: {e.response.status_code} - {error_detail}")

                except httpx.TimeoutException:
                    if attempt == self.max_retries - 1:
                        raise Exception(f"Request timeout after {self.max_retries} attempts")
                    time.sleep(2 ** attempt)

                except Exception as e:
                    if attempt == self.max_retries - 1:
                        raise Exception(f"Request failed: {str(e)}")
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
        if not self.base_url:
            raise ValueError("base_url is required for GenericAdapter")
        return True

    def __repr__(self) -> str:
        """String representation."""
        return f"<GenericAdapter(base_url='{self.base_url}')>"


# Convenience classes for common providers

class OpenRouterAdapter(GenericAdapter):
    """Adapter specifically for OpenRouter API."""

    def __init__(
        self,
        api_key: str,
        timeout: float = 120.0,
        max_retries: int = 3,
        site_url: Optional[str] = None,
        site_name: Optional[str] = None,
        **kwargs
    ):
        """
        Initialize OpenRouter adapter.

        Args:
            api_key: OpenRouter API key
            timeout: Request timeout in seconds
            max_retries: Maximum retry attempts
            site_url: Your site URL (for ranking)
            site_name: Your site name (for ranking)
            **kwargs: Additional configuration
        """
        additional_headers = {}
        if site_url:
            additional_headers["HTTP-Referer"] = site_url
        if site_name:
            additional_headers["X-Title"] = site_name

        super().__init__(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1/chat/completions",
            timeout=timeout,
            max_retries=max_retries,
            additional_headers=additional_headers,
            **kwargs
        )


class TogetherAdapter(GenericAdapter):
    """Adapter specifically for Together AI API."""

    def __init__(
        self,
        api_key: str,
        timeout: float = 120.0,
        max_retries: int = 3,
        **kwargs
    ):
        """
        Initialize Together AI adapter.

        Args:
            api_key: Together AI API key
            timeout: Request timeout in seconds
            max_retries: Maximum retry attempts
            **kwargs: Additional configuration
        """
        super().__init__(
            api_key=api_key,
            base_url="https://api.together.xyz/v1/chat/completions",
            timeout=timeout,
            max_retries=max_retries,
            **kwargs
        )


class FireworksAdapter(GenericAdapter):
    """Adapter specifically for Fireworks AI API."""

    def __init__(
        self,
        api_key: str,
        timeout: float = 120.0,
        max_retries: int = 3,
        **kwargs
    ):
        """
        Initialize Fireworks AI adapter.

        Args:
            api_key: Fireworks AI API key
            timeout: Request timeout in seconds
            max_retries: Maximum retry attempts
            **kwargs: Additional configuration
        """
        super().__init__(
            api_key=api_key,
            base_url="https://api.fireworks.ai/inference/v1/chat/completions",
            timeout=timeout,
            max_retries=max_retries,
            **kwargs
        )
