"""
Cost Calculator Utility

This module provides functionality to calculate the cost of LLM API calls
based on token usage and model pricing information.
"""

from typing import Optional, Dict, Any


# Pricing data (cost per million tokens in USD)
# Last updated: January 2025
MODEL_PRICING: Dict[str, Dict[str, float]] = {
    # OpenAI Models
    "gpt-4": {
        "input": 30.0,
        "output": 60.0
    },
    "gpt-4-32k": {
        "input": 60.0,
        "output": 120.0
    },
    "gpt-4-turbo": {
        "input": 10.0,
        "output": 30.0
    },
    "gpt-4-turbo-preview": {
        "input": 10.0,
        "output": 30.0
    },
    "gpt-4o": {
        "input": 5.0,
        "output": 15.0
    },
    "gpt-4o-mini": {
        "input": 0.15,
        "output": 0.6
    },
    "gpt-3.5-turbo": {
        "input": 0.5,
        "output": 1.5
    },
    "gpt-3.5-turbo-16k": {
        "input": 3.0,
        "output": 4.0
    },
    "o1-preview": {
        "input": 15.0,
        "output": 60.0
    },
    "o1-mini": {
        "input": 3.0,
        "output": 12.0
    },

    # Anthropic Claude Models
    "claude-3-opus-20240229": {
        "input": 15.0,
        "output": 75.0
    },
    "claude-3-sonnet-20240229": {
        "input": 3.0,
        "output": 15.0
    },
    "claude-3-haiku-20240307": {
        "input": 0.25,
        "output": 1.25
    },
    "claude-3-5-sonnet-20240620": {
        "input": 3.0,
        "output": 15.0
    },
    "claude-2.1": {
        "input": 8.0,
        "output": 24.0
    },
    "claude-2.0": {
        "input": 8.0,
        "output": 24.0
    },
    "claude-instant-1.2": {
        "input": 0.8,
        "output": 2.4
    },

    # Google Gemini Models
    "gemini-pro": {
        "input": 0.5,
        "output": 1.5
    },
    "gemini-1.5-pro": {
        "input": 3.5,
        "output": 10.5
    },
    "gemini-1.5-flash": {
        "input": 0.35,
        "output": 1.05
    },
    "gemini-2.0-flash-exp": {
        "input": 0.0,  # Free tier
        "output": 0.0
    },

    # Default fallback pricing
    "default": {
        "input": 1.0,
        "output": 2.0
    }
}


def get_model_pricing(model: str) -> Dict[str, float]:
    """
    Get pricing information for a specific model.

    Args:
        model: Model identifier (e.g., 'gpt-4', 'claude-3-opus-20240229')

    Returns:
        Dictionary with 'input' and 'output' cost per million tokens

    Example:
        >>> pricing = get_model_pricing("gpt-4")
        >>> print(pricing)
        {'input': 30.0, 'output': 60.0}
    """
    # Try exact match first
    if model in MODEL_PRICING:
        return MODEL_PRICING[model]

    # Try matching by prefix (for versioned models)
    for model_key in MODEL_PRICING.keys():
        if model.startswith(model_key):
            return MODEL_PRICING[model_key]

    # Check for variant suffixes
    model_base = model.split('-')[0] + '-' + model.split('-')[1] if '-' in model else model

    for model_key in MODEL_PRICING.keys():
        if model_key.startswith(model_base):
            return MODEL_PRICING[model_key]

    # Return default pricing if model not found
    return MODEL_PRICING["default"]


def calculate_cost(
    prompt_tokens: int,
    completion_tokens: int,
    model: str,
    custom_pricing: Optional[Dict[str, float]] = None
) -> float:
    """
    Calculate the cost of an LLM API call based on token usage.

    Args:
        prompt_tokens: Number of input/prompt tokens used
        completion_tokens: Number of output/completion tokens generated
        model: Model identifier (e.g., 'gpt-4', 'claude-3-opus-20240229')
        custom_pricing: Optional custom pricing dict with 'input' and 'output'
                       costs per million tokens (overrides default pricing)

    Returns:
        Total cost in USD (float)

    Example:
        >>> cost = calculate_cost(1000, 500, "gpt-4")
        >>> print(f"${cost:.6f}")
        $0.060000

        >>> custom = {"input": 10.0, "output": 20.0}
        >>> cost = calculate_cost(1000, 500, "custom-model", custom_pricing=custom)
        >>> print(f"${cost:.6f}")
        $0.020000
    """
    # Use custom pricing if provided, otherwise get model pricing
    if custom_pricing:
        pricing = custom_pricing
    else:
        pricing = get_model_pricing(model)

    # Calculate cost (pricing is per million tokens)
    input_cost = (prompt_tokens / 1_000_000) * pricing["input"]
    output_cost = (completion_tokens / 1_000_000) * pricing["output"]

    total_cost = input_cost + output_cost

    return round(total_cost, 10)  # Round to avoid floating point precision issues


def estimate_cost(
    prompt_tokens: int,
    estimated_completion_tokens: int,
    model: str
) -> Dict[str, float]:
    """
    Estimate the cost of an LLM API call before making it.

    Args:
        prompt_tokens: Number of input/prompt tokens
        estimated_completion_tokens: Estimated number of completion tokens
        model: Model identifier

    Returns:
        Dictionary containing:
            - estimated_cost: Estimated total cost
            - min_cost: Minimum cost (prompt only)
            - max_cost: Maximum cost (with estimated completion)
            - input_cost_per_million: Input cost per million tokens
            - output_cost_per_million: Output cost per million tokens

    Example:
        >>> estimate = estimate_cost(1000, 500, "gpt-4")
        >>> print(f"Estimated: ${estimate['estimated_cost']:.6f}")
    """
    pricing = get_model_pricing(model)

    input_cost = (prompt_tokens / 1_000_000) * pricing["input"]
    output_cost = (estimated_completion_tokens / 1_000_000) * pricing["output"]

    return {
        "estimated_cost": round(input_cost + output_cost, 10),
        "min_cost": round(input_cost, 10),
        "max_cost": round(input_cost + output_cost, 10),
        "input_cost_per_million": pricing["input"],
        "output_cost_per_million": pricing["output"]
    }


def add_custom_pricing(model: str, input_cost: float, output_cost: float) -> None:
    """
    Add custom pricing for a model not in the default pricing table.

    Args:
        model: Model identifier
        input_cost: Cost per million input tokens
        output_cost: Cost per million output tokens

    Example:
        >>> add_custom_pricing("my-custom-model", 5.0, 10.0)
        >>> cost = calculate_cost(1000, 500, "my-custom-model")
    """
    MODEL_PRICING[model] = {
        "input": input_cost,
        "output": output_cost
    }


def get_all_pricing() -> Dict[str, Dict[str, float]]:
    """
    Get all available pricing information.

    Returns:
        Dictionary of all model pricing

    Example:
        >>> all_pricing = get_all_pricing()
        >>> for model, pricing in all_pricing.items():
        ...     print(f"{model}: ${pricing['input']}/{pricing['output']} per M tokens")
    """
    return MODEL_PRICING.copy()


def format_cost(cost: float) -> str:
    """
    Format cost as a human-readable string.

    Args:
        cost: Cost in USD

    Returns:
        Formatted cost string

    Example:
        >>> print(format_cost(0.00012345))
        $0.000123
        >>> print(format_cost(1.23456))
        $1.23
    """
    if cost < 0.001:
        # Show more decimal places for very small amounts
        return f"${cost:.6f}"
    elif cost < 1.0:
        return f"${cost:.4f}"
    else:
        return f"${cost:.2f}"


def calculate_batch_cost(
    results: list[Dict[str, Any]],
    model: str
) -> Dict[str, Any]:
    """
    Calculate total cost for a batch of results.

    Args:
        results: List of result dictionaries with 'prompt_tokens' and 'completion_tokens'
        model: Model identifier

    Returns:
        Dictionary containing:
            - total_cost: Total cost for all results
            - avg_cost: Average cost per result
            - total_prompt_tokens: Total prompt tokens
            - total_completion_tokens: Total completion tokens
            - total_tokens: Total tokens

    Example:
        >>> results = [
        ...     {"prompt_tokens": 1000, "completion_tokens": 500},
        ...     {"prompt_tokens": 1200, "completion_tokens": 600}
        ... ]
        >>> batch_cost = calculate_batch_cost(results, "gpt-4")
        >>> print(f"Total: {format_cost(batch_cost['total_cost'])}")
    """
    total_prompt_tokens = 0
    total_completion_tokens = 0
    total_cost = 0.0

    for result in results:
        prompt_tokens = result.get("prompt_tokens", 0)
        completion_tokens = result.get("completion_tokens", 0)

        total_prompt_tokens += prompt_tokens
        total_completion_tokens += completion_tokens

        cost = calculate_cost(prompt_tokens, completion_tokens, model)
        total_cost += cost

    return {
        "total_cost": round(total_cost, 10),
        "avg_cost": round(total_cost / len(results), 10) if results else 0.0,
        "total_prompt_tokens": total_prompt_tokens,
        "total_completion_tokens": total_completion_tokens,
        "total_tokens": total_prompt_tokens + total_completion_tokens
    }
