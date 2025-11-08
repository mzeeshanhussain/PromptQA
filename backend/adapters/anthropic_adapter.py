"""
Anthropic API Adapter

This module provides an adapter for Anthropic's Claude API, supporting
Claude 3 models (Opus, Sonnet, Haiku) and other Anthropic models.
"""

from typing import Dict, Any, Optional, List
import time
import httpx
from adapters.base import BaseLLMAdapter


class AnthropicAdapter(BaseLLMAdapter):
    """
    Adapter for Anthropic's Claude API.

    Supports Claude 3 models (Opus, Sonnet, Haiku) and other Anthropic models.
    Note: Anthropic uses a different message format than OpenAI.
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
        Initialize Anthropic adapter.

        Args:
            api_key: Anthropic API key
            base_url: Optional custom base URL (default: https://api.anthropic.com/v1)
            timeout: Request timeout in seconds
            max_retries: Maximum retry attempts
            **kwargs: Additional configuration
        """
        super().__init__(api_key, base_url, timeout, max_retries, **kwargs)
        self.api_version = kwargs.get("api_version", "2023-06-01")

    def get_default_endpoint(self) -> str:
        """Get default Anthropic API endpoint."""
        return "https://api.anthropic.com/v1/messages"

    def get_headers(self) -> Dict[str, str]:
        """
        Get HTTP headers for Anthropic API requests.

        Returns:
            Dictionary of HTTP headers
        """
        return {
            "x-api-key": self.api_key,
            "anthropic-version": self.api_version,
            "Content-Type": "application/json"
        }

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
        Format request payload for Anthropic API.

        Args:
            model: Model identifier (e.g., 'claude-3-opus-20240229')
            messages: List of message dictionaries with 'role' and 'content'
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens to generate (required for Anthropic)
            top_p: Nucleus sampling parameter (0-1)
            **kwargs: Additional parameters (stop_sequences, etc.)

        Returns:
            Formatted request payload dictionary
        """
        # Extract system prompt if present
        system_prompt = None
        filtered_messages = []

        for msg in messages:
            if msg["role"] == "system":
                if system_prompt:
                    system_prompt += f"\n\n{msg['content']}"
                else:
                    system_prompt = msg["content"]
            else:
                filtered_messages.append(msg)

        # Anthropic requires max_tokens
        if max_tokens is None:
            max_tokens = 4096  # Default value

        payload = {
            "model": model,
            "messages": filtered_messages,
            "max_tokens": max_tokens
        }

        # Add system prompt if present
        if system_prompt:
            payload["system"] = system_prompt

        # Add optional parameters if provided
        if temperature is not None:
            payload["temperature"] = temperature

        if top_p is not None:
            payload["top_p"] = top_p

        # Add additional parameters
        supported_params = [
            "stop_sequences",
            "metadata",
            "stream",
            "top_k"
        ]

        for param in supported_params:
            if param in kwargs:
                payload[param] = kwargs[param]

        return payload

    def parse_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse Anthropic API response.

        Args:
            response: Raw API response dictionary

        Returns:
            Dictionary containing:
                - response_text: Generated text
                - prompt_tokens: Prompt token count (input_tokens)
                - completion_tokens: Completion token count (output_tokens)
                - total_tokens: Total token count
                - model_used: Model that was used
                - finish_reason: Why generation stopped (stop_reason)
        """
        try:
            # Anthropic returns content as a list
            content = response.get("content", [])
            response_text = ""

            for block in content:
                if block.get("type") == "text":
                    response_text += block.get("text", "")

            usage = response.get("usage", {})
            input_tokens = usage.get("input_tokens", 0)
            output_tokens = usage.get("output_tokens", 0)

            return {
                "response_text": response_text,
                "prompt_tokens": input_tokens,
                "completion_tokens": output_tokens,
                "total_tokens": input_tokens + output_tokens,
                "model_used": response.get("model", "unknown"),
                "finish_reason": response.get("stop_reason", "unknown")
            }
        except (KeyError, IndexError) as e:
            raise Exception(f"Failed to parse Anthropic response: {e}")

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
        Send synchronous request to Anthropic API.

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
                        if not error_detail:
                            error_detail = error_json.get("message", str(e))
                    except:
                        error_detail = e.response.text

                    if attempt == self.max_retries - 1:
                        raise Exception(
                            f"Anthropic API error after {self.max_retries} attempts: "
                            f"{e.response.status_code} - {error_detail}"
                        )

                    # Retry on rate limits and server errors
                    if e.response.status_code in [429, 500, 502, 503, 504, 529]:
                        wait_time = 2 ** attempt
                        time.sleep(wait_time)
                        continue

                    raise Exception(f"Anthropic API error: {e.response.status_code} - {error_detail}")

                except httpx.TimeoutException:
                    if attempt == self.max_retries - 1:
                        raise Exception(f"Request timeout after {self.max_retries} attempts")
                    time.sleep(2 ** attempt)

                except Exception as e:
                    if attempt == self.max_retries - 1:
                        raise Exception(f"Anthropic request failed: {str(e)}")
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
        # Common Claude models
        supported_prefixes = [
            "claude-3",
            "claude-2",
            "claude-instant"
        ]

        if any(model.startswith(prefix) for prefix in supported_prefixes):
            return True

        # Allow any model (might be a new model)
        return True

    def __repr__(self) -> str:
        """String representation."""
        return f"<AnthropicAdapter(base_url='{self.get_endpoint()}', api_version='{self.api_version}')>"
