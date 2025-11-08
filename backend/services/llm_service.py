"""
LLM Service for Provider Communication

This module provides the core LLM calling logic with adapter factory pattern,
error handling, and retry mechanisms for communicating with different LLM providers.
"""

import os
from typing import Dict, Any, Optional, List
from adapters.base import BaseLLMAdapter
from adapters.openai_adapter import OpenAIAdapter
from adapters.anthropic_adapter import AnthropicAdapter
from adapters.google_adapter import GoogleAdapter
from adapters.generic_adapter import (
    GenericAdapter,
    OpenRouterAdapter,
    TogetherAdapter,
    FireworksAdapter
)


# Adapter registry mapping provider names to adapter classes
ADAPTER_REGISTRY: Dict[str, type[BaseLLMAdapter]] = {
    "openai": OpenAIAdapter,
    "anthropic": AnthropicAdapter,
    "google": GoogleAdapter,
    "openrouter": OpenRouterAdapter,
    "together": TogetherAdapter,
    "fireworks": FireworksAdapter,
    "generic": GenericAdapter,
}


def register_adapter(provider: str, adapter_class: type[BaseLLMAdapter]) -> None:
    """
    Register a custom adapter for a provider.

    Args:
        provider: Provider name (lowercase)
        adapter_class: Adapter class that inherits from BaseLLMAdapter

    Example:
        >>> register_adapter("custom", CustomAdapter)
    """
    ADAPTER_REGISTRY[provider.lower()] = adapter_class


def get_adapter(
    provider: str,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    timeout: float = 120.0,
    max_retries: int = 3,
    **kwargs
) -> BaseLLMAdapter:
    """
    Get the appropriate adapter instance for a given provider.

    This function implements the adapter factory pattern, returning the correct
    adapter based on the provider name. API keys are fetched from environment
    variables if not explicitly provided.

    Args:
        provider: Provider name (openai, anthropic, google, etc.)
        api_key: API key (if None, fetched from environment variables)
        base_url: Optional custom base URL for API endpoint
        timeout: Request timeout in seconds
        max_retries: Maximum number of retry attempts
        **kwargs: Additional provider-specific configuration

    Returns:
        BaseLLMAdapter: Configured adapter instance for the provider

    Raises:
        ValueError: If provider is not supported or API key is missing

    Example:
        >>> adapter = get_adapter("openai")
        >>> response = await adapter.send_request_async("gpt-4", messages)
    """
    provider_lower = provider.lower()

    # Check if provider is supported
    if provider_lower not in ADAPTER_REGISTRY:
        raise ValueError(
            f"Unsupported provider: {provider}. "
            f"Available providers: {', '.join(ADAPTER_REGISTRY.keys())}"
        )

    # Get API key from environment if not provided
    if api_key is None:
        api_key = _get_api_key_from_env(provider_lower)

    if not api_key:
        raise ValueError(
            f"API key not provided and not found in environment variables for provider: {provider}. "
            f"Please set {_get_env_var_name(provider_lower)} environment variable."
        )

    # Get adapter class from registry
    adapter_class = ADAPTER_REGISTRY[provider_lower]

    # Create adapter instance
    try:
        adapter = adapter_class(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            **kwargs
        )

        # Validate configuration
        adapter.validate_config()

        return adapter
    except Exception as e:
        raise ValueError(f"Failed to initialize adapter for {provider}: {str(e)}")


def _get_api_key_from_env(provider: str) -> Optional[str]:
    """
    Get API key from environment variables for a given provider.

    Args:
        provider: Provider name (lowercase)

    Returns:
        API key string or None if not found
    """
    env_var_name = _get_env_var_name(provider)
    return os.getenv(env_var_name)


def _get_env_var_name(provider: str) -> str:
    """
    Get the environment variable name for a provider's API key.

    Args:
        provider: Provider name (lowercase)

    Returns:
        Environment variable name
    """
    # Map provider names to their standard env var names
    env_var_mapping = {
        "openai": "OPENAI_API_KEY",
        "anthropic": "ANTHROPIC_API_KEY",
        "google": "GOOGLE_API_KEY",
        "openrouter": "OPENROUTER_API_KEY",
        "together": "TOGETHER_API_KEY",
        "fireworks": "FIREWORKS_API_KEY",
        "generic": "GENERIC_API_KEY",
    }

    return env_var_mapping.get(provider, f"{provider.upper()}_API_KEY")


async def send_llm_request(
    provider: str,
    model: str,
    messages: List[Dict[str, str]],
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
    top_p: Optional[float] = None,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    timeout: float = 120.0,
    max_retries: int = 3,
    **kwargs
) -> Dict[str, Any]:
    """
    Send an async request to an LLM provider using the appropriate adapter.

    This is the main function for sending requests to LLM providers. It handles
    adapter selection, request formatting, and error handling.

    Args:
        provider: Provider name (openai, anthropic, google, etc.)
        model: Model identifier (e.g., 'gpt-4', 'claude-3-opus-20240229')
        messages: List of message dictionaries with 'role' and 'content'
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate
        top_p: Nucleus sampling parameter
        api_key: API key (if None, fetched from environment)
        base_url: Optional custom base URL
        timeout: Request timeout in seconds
        max_retries: Maximum retry attempts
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
        ValueError: If provider/configuration is invalid
        Exception: If request fails after retries

    Example:
        >>> response = await send_llm_request(
        ...     provider="openai",
        ...     model="gpt-4",
        ...     messages=[{"role": "user", "content": "Hello!"}]
        ... )
        >>> print(response["response_text"])
    """
    # Get adapter for the provider
    adapter = get_adapter(
        provider=provider,
        api_key=api_key,
        base_url=base_url,
        timeout=timeout,
        max_retries=max_retries,
        **kwargs
    )

    # Send async request
    try:
        response = await adapter.send_request_async(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=top_p,
            **kwargs
        )
        return response
    except Exception as e:
        # Log error and re-raise with context
        error_msg = f"LLM request failed for {provider}/{model}: {str(e)}"
        raise Exception(error_msg) from e


def prepare_messages_from_test_case(
    system_prompt: Optional[str] = None,
    global_prompt: Optional[str] = None,
    conversation_history: Optional[List[Dict[str, str]]] = None,
    prompt: str = ""
) -> List[Dict[str, str]]:
    """
    Prepare message list from test case components.

    This helper function assembles the complete message list from various
    prompt components in a test case.

    Args:
        system_prompt: System-level instructions
        global_prompt: Global context or instructions
        conversation_history: Previous conversation messages
        prompt: The actual user prompt

    Returns:
        List of message dictionaries with 'role' and 'content'

    Example:
        >>> messages = prepare_messages_from_test_case(
        ...     system_prompt="You are a helpful assistant.",
        ...     prompt="What is 2+2?"
        ... )
    """
    messages = []

    # Add system prompt if provided
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})

    # Add global prompt as system message or append to system prompt
    if global_prompt:
        if not system_prompt:
            messages.append({"role": "system", "content": global_prompt})
        else:
            # Append to existing system prompt
            messages[0]["content"] += f"\n\n{global_prompt}"

    # Add conversation history
    if conversation_history:
        messages.extend(conversation_history)

    # Add current user prompt
    if prompt:
        messages.append({"role": "user", "content": prompt})

    return messages


def list_available_providers() -> List[str]:
    """
    Get list of all available provider names.

    Returns:
        List of provider names that can be used with get_adapter()

    Example:
        >>> providers = list_available_providers()
        >>> print(providers)
        ['openai', 'anthropic', 'google', ...]
    """
    return list(ADAPTER_REGISTRY.keys())


def validate_provider_config(
    provider: str,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    **kwargs
) -> tuple[bool, Optional[str]]:
    """
    Validate provider configuration without making an API call.

    Args:
        provider: Provider name
        api_key: API key (if None, checked in environment)
        base_url: Optional base URL
        **kwargs: Additional configuration

    Returns:
        Tuple of (is_valid, error_message)
        - is_valid: True if configuration is valid
        - error_message: Error description if invalid, None otherwise

    Example:
        >>> is_valid, error = validate_provider_config("openai")
        >>> if not is_valid:
        ...     print(f"Configuration error: {error}")
    """
    try:
        adapter = get_adapter(
            provider=provider,
            api_key=api_key,
            base_url=base_url,
            **kwargs
        )
        adapter.validate_config()
        return True, None
    except Exception as e:
        return False, str(e)


def get_provider_info(provider: str) -> Dict[str, Any]:
    """
    Get information about a provider.

    Args:
        provider: Provider name

    Returns:
        Dictionary with provider information:
            - name: Provider name
            - adapter_class: Adapter class name
            - env_var: Environment variable name for API key
            - available: Whether adapter is available in registry

    Example:
        >>> info = get_provider_info("openai")
        >>> print(info["env_var"])
        OPENAI_API_KEY
    """
    provider_lower = provider.lower()

    return {
        "name": provider_lower,
        "adapter_class": ADAPTER_REGISTRY.get(provider_lower).__name__ if provider_lower in ADAPTER_REGISTRY else None,
        "env_var": _get_env_var_name(provider_lower),
        "available": provider_lower in ADAPTER_REGISTRY,
        "has_api_key": bool(_get_api_key_from_env(provider_lower))
    }
