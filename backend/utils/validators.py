"""
Validation Helper Functions

This module provides validation utilities for test case configurations,
API inputs, and other data validation needs in the PromptQA application.
"""

from typing import Optional, List, Dict, Any
import re
import json


def validate_model_name(model: str, provider: str) -> tuple[bool, Optional[str]]:
    """
    Validate that a model name is valid for a given provider.

    Args:
        model: Model identifier
        provider: Provider name

    Returns:
        Tuple of (is_valid, error_message)

    Example:
        >>> valid, error = validate_model_name("gpt-4", "openai")
        >>> if not valid:
        ...     print(f"Error: {error}")
    """
    if not model or not isinstance(model, str):
        return False, "Model name must be a non-empty string"

    if len(model.strip()) == 0:
        return False, "Model name cannot be empty"

    # Provider-specific validation
    provider = provider.lower()

    if provider == "openai":
        valid_prefixes = ["gpt-3.5", "gpt-4", "o1-", "text-", "davinci", "curie", "babbage", "ada"]
        if not any(model.startswith(prefix) for prefix in valid_prefixes):
            return False, f"Invalid OpenAI model name: {model}"

    elif provider == "anthropic":
        valid_prefixes = ["claude-", "claude-instant"]
        if not any(model.startswith(prefix) for prefix in valid_prefixes):
            return False, f"Invalid Anthropic model name: {model}"

    elif provider == "google":
        valid_prefixes = ["gemini-", "palm-", "bison"]
        if not any(model.startswith(prefix) for prefix in valid_prefixes):
            return False, f"Invalid Google model name: {model}"

    return True, None


def validate_temperature(temperature: Optional[float]) -> tuple[bool, Optional[str]]:
    """
    Validate temperature parameter.

    Args:
        temperature: Temperature value

    Returns:
        Tuple of (is_valid, error_message)

    Example:
        >>> valid, error = validate_temperature(0.7)
        >>> if valid:
        ...     print("Temperature is valid")
    """
    if temperature is None:
        return True, None

    if not isinstance(temperature, (int, float)):
        return False, "Temperature must be a number"

    if temperature < 0.0 or temperature > 2.0:
        return False, "Temperature must be between 0.0 and 2.0"

    return True, None


def validate_max_tokens(max_tokens: Optional[int]) -> tuple[bool, Optional[str]]:
    """
    Validate max_tokens parameter.

    Args:
        max_tokens: Maximum tokens value

    Returns:
        Tuple of (is_valid, error_message)

    Example:
        >>> valid, error = validate_max_tokens(1000)
        >>> if valid:
        ...     print("Max tokens is valid")
    """
    if max_tokens is None:
        return True, None

    if not isinstance(max_tokens, int):
        return False, "max_tokens must be an integer"

    if max_tokens <= 0:
        return False, "max_tokens must be greater than 0"

    if max_tokens > 128000:  # Reasonable upper limit
        return False, "max_tokens exceeds maximum allowed value (128000)"

    return True, None


def validate_top_p(top_p: Optional[float]) -> tuple[bool, Optional[str]]:
    """
    Validate top_p parameter.

    Args:
        top_p: Top-p value

    Returns:
        Tuple of (is_valid, error_message)

    Example:
        >>> valid, error = validate_top_p(0.9)
        >>> if valid:
        ...     print("Top-p is valid")
    """
    if top_p is None:
        return True, None

    if not isinstance(top_p, (int, float)):
        return False, "top_p must be a number"

    if top_p < 0.0 or top_p > 1.0:
        return False, "top_p must be between 0.0 and 1.0"

    return True, None


def validate_runs(runs: int) -> tuple[bool, Optional[str]]:
    """
    Validate number of test runs.

    Args:
        runs: Number of runs

    Returns:
        Tuple of (is_valid, error_message)

    Example:
        >>> valid, error = validate_runs(5)
        >>> if valid:
        ...     print("Runs value is valid")
    """
    if not isinstance(runs, int):
        return False, "runs must be an integer"

    if runs < 1:
        return False, "runs must be at least 1"

    if runs > 100:
        return False, "runs cannot exceed 100 (to prevent excessive API usage)"

    return True, None


def validate_provider(provider: str) -> tuple[bool, Optional[str]]:
    """
    Validate provider name.

    Args:
        provider: Provider name

    Returns:
        Tuple of (is_valid, error_message)

    Example:
        >>> valid, error = validate_provider("openai")
        >>> if valid:
        ...     print("Provider is valid")
    """
    if not provider or not isinstance(provider, str):
        return False, "Provider must be a non-empty string"

    valid_providers = [
        "openai",
        "anthropic",
        "google",
        "openrouter",
        "together",
        "fireworks",
        "generic"
    ]

    provider_lower = provider.lower()

    if provider_lower not in valid_providers:
        return False, f"Unknown provider: {provider}. Valid providers: {', '.join(valid_providers)}"

    return True, None


def validate_api_key(api_key: str) -> tuple[bool, Optional[str]]:
    """
    Validate API key format.

    Args:
        api_key: API key string

    Returns:
        Tuple of (is_valid, error_message)

    Example:
        >>> valid, error = validate_api_key("sk-1234567890")
        >>> if valid:
        ...     print("API key format is valid")
    """
    if not api_key or not isinstance(api_key, str):
        return False, "API key must be a non-empty string"

    if len(api_key.strip()) == 0:
        return False, "API key cannot be empty"

    if len(api_key) < 10:
        return False, "API key appears to be too short"

    # Check for common placeholder values
    placeholders = ["your-api-key", "api-key-here", "xxx", "test", "placeholder"]
    if api_key.lower() in placeholders:
        return False, "API key appears to be a placeholder value"

    return True, None


def validate_conversation_history(
    conversation_history: Optional[List[Dict[str, str]]]
) -> tuple[bool, Optional[str]]:
    """
    Validate conversation history format.

    Args:
        conversation_history: List of message dictionaries

    Returns:
        Tuple of (is_valid, error_message)

    Example:
        >>> history = [{"role": "user", "content": "Hello"}]
        >>> valid, error = validate_conversation_history(history)
        >>> if valid:
        ...     print("Conversation history is valid")
    """
    if conversation_history is None:
        return True, None

    if not isinstance(conversation_history, list):
        return False, "Conversation history must be a list"

    valid_roles = ["system", "user", "assistant"]

    for i, message in enumerate(conversation_history):
        if not isinstance(message, dict):
            return False, f"Message at index {i} must be a dictionary"

        if "role" not in message:
            return False, f"Message at index {i} is missing 'role' field"

        if "content" not in message:
            return False, f"Message at index {i} is missing 'content' field"

        if message["role"] not in valid_roles:
            return False, f"Message at index {i} has invalid role: {message['role']}"

        if not isinstance(message["content"], str):
            return False, f"Message at index {i} content must be a string"

    return True, None


def validate_evaluation_criteria(
    criteria: Optional[List[Dict[str, Any]]]
) -> tuple[bool, Optional[str]]:
    """
    Validate evaluation criteria format.

    Args:
        criteria: List of criterion dictionaries

    Returns:
        Tuple of (is_valid, error_message)

    Example:
        >>> criteria = [{"name": "Quality", "description": "Output quality"}]
        >>> valid, error = validate_evaluation_criteria(criteria)
        >>> if valid:
        ...     print("Evaluation criteria is valid")
    """
    if criteria is None:
        return True, None

    if not isinstance(criteria, list):
        return False, "Evaluation criteria must be a list"

    if len(criteria) == 0:
        return False, "Evaluation criteria cannot be empty"

    for i, criterion in enumerate(criteria):
        if not isinstance(criterion, dict):
            return False, f"Criterion at index {i} must be a dictionary"

        if "name" not in criterion:
            return False, f"Criterion at index {i} is missing 'name' field"

        if "description" not in criterion:
            return False, f"Criterion at index {i} is missing 'description' field"

        if not isinstance(criterion["name"], str) or len(criterion["name"].strip()) == 0:
            return False, f"Criterion at index {i} has invalid name"

        if not isinstance(criterion["description"], str) or len(criterion["description"].strip()) == 0:
            return False, f"Criterion at index {i} has invalid description"

        # Validate optional weight field
        if "weight" in criterion:
            weight = criterion["weight"]
            if not isinstance(weight, (int, float)):
                return False, f"Criterion at index {i} has invalid weight (must be a number)"
            if weight < 0:
                return False, f"Criterion at index {i} has negative weight"

    return True, None


def validate_json_string(json_str: str) -> tuple[bool, Optional[str]]:
    """
    Validate that a string is valid JSON.

    Args:
        json_str: JSON string to validate

    Returns:
        Tuple of (is_valid, error_message)

    Example:
        >>> valid, error = validate_json_string('{"key": "value"}')
        >>> if valid:
        ...     print("JSON is valid")
    """
    if not json_str or not isinstance(json_str, str):
        return False, "JSON string must be a non-empty string"

    try:
        json.loads(json_str)
        return True, None
    except json.JSONDecodeError as e:
        return False, f"Invalid JSON: {str(e)}"


def validate_url(url: str) -> tuple[bool, Optional[str]]:
    """
    Validate URL format.

    Args:
        url: URL string

    Returns:
        Tuple of (is_valid, error_message)

    Example:
        >>> valid, error = validate_url("https://api.example.com")
        >>> if valid:
        ...     print("URL is valid")
    """
    if not url or not isinstance(url, str):
        return False, "URL must be a non-empty string"

    # Basic URL pattern
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
        r'localhost|'  # localhost
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # or IP
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)

    if not url_pattern.match(url):
        return False, "Invalid URL format"

    return True, None


def validate_test_case_config(config: Dict[str, Any]) -> tuple[bool, List[str]]:
    """
    Validate complete test case configuration.

    Args:
        config: Test case configuration dictionary

    Returns:
        Tuple of (is_valid, list_of_error_messages)

    Example:
        >>> config = {
        ...     "name": "Test",
        ...     "provider": "openai",
        ...     "model": "gpt-4",
        ...     "prompt": "Hello"
        ... }
        >>> valid, errors = validate_test_case_config(config)
        >>> if not valid:
        ...     for error in errors:
        ...         print(f"Error: {error}")
    """
    errors = []

    # Required fields
    required_fields = ["name", "provider", "model", "prompt"]
    for field in required_fields:
        if field not in config:
            errors.append(f"Missing required field: {field}")

    if errors:
        return False, errors

    # Validate individual fields
    if not config["name"] or not isinstance(config["name"], str):
        errors.append("Name must be a non-empty string")

    valid, error = validate_provider(config["provider"])
    if not valid:
        errors.append(error)

    valid, error = validate_model_name(config["model"], config["provider"])
    if not valid:
        errors.append(error)

    if not config["prompt"] or not isinstance(config["prompt"], str):
        errors.append("Prompt must be a non-empty string")

    # Validate optional fields
    if "temperature" in config:
        valid, error = validate_temperature(config["temperature"])
        if not valid:
            errors.append(error)

    if "max_tokens" in config:
        valid, error = validate_max_tokens(config["max_tokens"])
        if not valid:
            errors.append(error)

    if "top_p" in config:
        valid, error = validate_top_p(config["top_p"])
        if not valid:
            errors.append(error)

    if "runs" in config:
        valid, error = validate_runs(config["runs"])
        if not valid:
            errors.append(error)

    if "conversation_history" in config:
        valid, error = validate_conversation_history(config["conversation_history"])
        if not valid:
            errors.append(error)

    if "evaluation_criteria" in config:
        valid, error = validate_evaluation_criteria(config["evaluation_criteria"])
        if not valid:
            errors.append(error)

    return len(errors) == 0, errors


def sanitize_string(text: str, max_length: Optional[int] = None) -> str:
    """
    Sanitize a string by removing control characters and trimming.

    Args:
        text: Input text
        max_length: Optional maximum length to truncate to

    Returns:
        Sanitized string

    Example:
        >>> sanitized = sanitize_string("  Hello\\nWorld  ", max_length=10)
        >>> print(sanitized)
    """
    if not isinstance(text, str):
        return ""

    # Remove control characters except newlines and tabs
    text = re.sub(r'[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F]', '', text)

    # Trim whitespace
    text = text.strip()

    # Truncate if needed
    if max_length and len(text) > max_length:
        text = text[:max_length]

    return text


def is_valid_email(email: str) -> bool:
    """
    Check if an email address is valid.

    Args:
        email: Email address string

    Returns:
        True if email is valid

    Example:
        >>> if is_valid_email("user@example.com"):
        ...     print("Valid email")
    """
    if not email or not isinstance(email, str):
        return False

    pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    return bool(pattern.match(email))
