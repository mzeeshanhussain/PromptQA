"""
Google Gemini API Adapter

This module provides an adapter for Google's Gemini API, supporting
Gemini Pro, Gemini Pro Vision, and other Google AI models.
"""

from typing import Dict, Any, Optional, List
import time
import httpx
from adapters.base import BaseLLMAdapter


class GoogleAdapter(BaseLLMAdapter):
    """
    Adapter for Google's Gemini API.

    Supports Gemini Pro, Gemini Pro Vision, and other Google AI models.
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
        Initialize Google Gemini adapter.

        Args:
            api_key: Google AI API key
            base_url: Optional custom base URL
            timeout: Request timeout in seconds
            max_retries: Maximum retry attempts
            **kwargs: Additional configuration
        """
        super().__init__(api_key, base_url, timeout, max_retries, **kwargs)

    def get_default_endpoint(self) -> str:
        """Get default Google AI API endpoint."""
        return "https://generativelanguage.googleapis.com/v1beta/models"

    def get_endpoint_for_model(self, model: str) -> str:
        """
        Get the specific endpoint URL for a model.

        Args:
            model: Model identifier

        Returns:
            Full endpoint URL for the model
        """
        base = self.base_url if self.base_url else self.get_default_endpoint()
        return f"{base}/{model}:generateContent?key={self.api_key}"

    def get_headers(self) -> Dict[str, str]:
        """
        Get HTTP headers for Google AI API requests.

        Returns:
            Dictionary of HTTP headers
        """
        return {
            "Content-Type": "application/json"
        }

    def convert_messages_to_google_format(self, messages: List[Dict[str, str]]) -> tuple[Optional[str], List[Dict[str, Any]]]:
        """
        Convert OpenAI-style messages to Google's format.

        Args:
            messages: List of message dictionaries with 'role' and 'content'

        Returns:
            Tuple of (system_instruction, contents) where:
                - system_instruction: System prompt if present
                - contents: List of content dictionaries in Google format
        """
        system_instruction = None
        contents = []

        for msg in messages:
            role = msg["role"]
            content = msg["content"]

            if role == "system":
                # Google uses systemInstruction for system prompts
                if system_instruction:
                    system_instruction += f"\n\n{content}"
                else:
                    system_instruction = content
            elif role == "user":
                contents.append({
                    "role": "user",
                    "parts": [{"text": content}]
                })
            elif role == "assistant":
                contents.append({
                    "role": "model",
                    "parts": [{"text": content}]
                })

        return system_instruction, contents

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
        Format request payload for Google AI API.

        Args:
            model: Model identifier (e.g., 'gemini-pro')
            messages: List of message dictionaries
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens to generate
            top_p: Nucleus sampling parameter (0-1)
            **kwargs: Additional parameters (top_k, etc.)

        Returns:
            Formatted request payload dictionary
        """
        system_instruction, contents = self.convert_messages_to_google_format(messages)

        payload = {
            "contents": contents
        }

        # Add system instruction if present
        if system_instruction:
            payload["systemInstruction"] = {
                "parts": [{"text": system_instruction}]
            }

        # Build generation config
        generation_config = {}

        if temperature is not None:
            generation_config["temperature"] = temperature

        if max_tokens is not None:
            generation_config["maxOutputTokens"] = max_tokens

        if top_p is not None:
            generation_config["topP"] = top_p

        # Add additional parameters
        if "top_k" in kwargs:
            generation_config["topK"] = kwargs["top_k"]

        if "stop_sequences" in kwargs:
            generation_config["stopSequences"] = kwargs["stop_sequences"]

        if generation_config:
            payload["generationConfig"] = generation_config

        # Add safety settings if provided
        if "safety_settings" in kwargs:
            payload["safetySettings"] = kwargs["safety_settings"]

        return payload

    def parse_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse Google AI API response.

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
            candidates = response.get("candidates", [])
            if not candidates:
                raise Exception("No candidates in response")

            candidate = candidates[0]
            content = candidate.get("content", {})
            parts = content.get("parts", [])

            # Extract text from parts
            response_text = ""
            for part in parts:
                if "text" in part:
                    response_text += part["text"]

            # Extract token usage
            usage_metadata = response.get("usageMetadata", {})
            prompt_tokens = usage_metadata.get("promptTokenCount", 0)
            completion_tokens = usage_metadata.get("candidatesTokenCount", 0)
            total_tokens = usage_metadata.get("totalTokenCount", prompt_tokens + completion_tokens)

            # Extract finish reason
            finish_reason = candidate.get("finishReason", "UNKNOWN")

            return {
                "response_text": response_text,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": total_tokens,
                "model_used": response.get("modelVersion", "unknown"),
                "finish_reason": finish_reason
            }
        except (KeyError, IndexError) as e:
            raise Exception(f"Failed to parse Google response: {e}")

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
        Send synchronous request to Google AI API.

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
        endpoint = self.get_endpoint_for_model(model)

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
                            f"Google AI API error after {self.max_retries} attempts: "
                            f"{e.response.status_code} - {error_detail}"
                        )

                    # Retry on rate limits and server errors
                    if e.response.status_code in [429, 500, 502, 503, 504]:
                        wait_time = 2 ** attempt
                        time.sleep(wait_time)
                        continue

                    raise Exception(f"Google AI API error: {e.response.status_code} - {error_detail}")

                except httpx.TimeoutException:
                    if attempt == self.max_retries - 1:
                        raise Exception(f"Request timeout after {self.max_retries} attempts")
                    time.sleep(2 ** attempt)

                except Exception as e:
                    if attempt == self.max_retries - 1:
                        raise Exception(f"Google AI request failed: {str(e)}")
                    time.sleep(2 ** attempt)

        raise Exception("Request failed unexpectedly")

    def validate_model(self, model: str) -> bool:
        """
        Validate if the model is supported.

        Args:
            model: Model identifier

        Returns:
            True if model is valid
        """
        # Common Gemini models
        supported_prefixes = [
            "gemini-pro",
            "gemini-1.5",
            "gemini-2.0"
        ]

        if any(model.startswith(prefix) for prefix in supported_prefixes):
            return True

        # Allow any model (might be a new model)
        return True

    def __repr__(self) -> str:
        """String representation."""
        return f"<GoogleAdapter(base_url='{self.get_default_endpoint()}')>"
