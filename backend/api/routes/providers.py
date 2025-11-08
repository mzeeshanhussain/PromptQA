"""
Provider Management Routes

This module provides API endpoints for managing LLM providers, including
listing providers, getting provider details, models, and testing connections.
"""

import json
import os
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException
from fastapi import status as http_status
from pydantic import BaseModel, Field

from services.llm_service import send_llm_request


router = APIRouter(prefix="/api/providers", tags=["Providers"])


# Pydantic models for request/response
class TestConnectionRequest(BaseModel):
    """Request model for testing provider connection."""
    provider: str = Field(..., description="Provider name")
    model: str = Field(..., description="Model identifier")
    api_key: Optional[str] = Field(None, description="API key (optional if set in env)")
    base_url: Optional[str] = Field(None, description="Custom base URL")
    test_prompt: str = Field(default="Say 'Hello'", description="Test prompt to send")

    class Config:
        extra = "allow"


class TestConnectionResponse(BaseModel):
    """Response model for connection test."""
    success: bool
    message: str
    response_text: Optional[str] = None
    latency: Optional[float] = None
    error: Optional[str] = None


class ProviderInfo(BaseModel):
    """Provider information model."""
    id: str
    name: str
    base_url: str
    auth_type: str
    default_model: str
    request_format: str
    models: List[Dict[str, Any]]


class ModelInfo(BaseModel):
    """Model information model."""
    id: str
    name: str
    context_window: Optional[int] = None
    cost_per_1k_input: Optional[float] = None
    cost_per_1k_output: Optional[float] = None


def load_providers_config() -> Dict[str, Any]:
    """Load providers configuration from JSON file."""
    try:
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            "config",
            "providers.json"
        )

        with open(config_path, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Providers configuration file not found"
        )
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Invalid providers configuration: {str(e)}"
        )


@router.get("", response_model=List[ProviderInfo])
def list_providers():
    """List all available LLM providers."""
    config = load_providers_config()
    providers_data = config.get("providers", {})

    providers = []
    for provider_id, provider_config in providers_data.items():
        providers.append(
            ProviderInfo(
                id=provider_id,
                name=provider_config.get("name", provider_id),
                base_url=provider_config.get("base_url", ""),
                auth_type=provider_config.get("auth_type", "bearer"),
                default_model=provider_config.get("default_model", ""),
                request_format=provider_config.get("request_format", "openai"),
                models=provider_config.get("models", [])
            )
        )

    return providers


@router.get("/{provider_id}", response_model=ProviderInfo)
def get_provider(provider_id: str):
    """Get detailed information about a specific provider."""
    config = load_providers_config()
    providers_data = config.get("providers", {})
    
    # Normalize provider_id to lowercase for case-insensitive matching
    provider_id = provider_id.lower()

    if provider_id not in providers_data:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=f"Provider '{provider_id}' not found"
        )

    provider_config = providers_data[provider_id]

    return ProviderInfo(
        id=provider_id,
        name=provider_config.get("name", provider_id),
        base_url=provider_config.get("base_url", ""),
        auth_type=provider_config.get("auth_type", "bearer"),
        default_model=provider_config.get("default_model", ""),
        request_format=provider_config.get("request_format", "openai"),
        models=provider_config.get("models", [])
    )


@router.get("/{provider_id}/models", response_model=List[ModelInfo])
def get_provider_models(provider_id: str):
    """Get list of available models for a specific provider."""
    config = load_providers_config()
    providers_data = config.get("providers", {})
    
    # Normalize provider_id to lowercase for case-insensitive matching
    provider_id = provider_id.lower()

    if provider_id not in providers_data:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=f"Provider '{provider_id}' not found"
        )

    provider_config = providers_data[provider_id]
    models = provider_config.get("models", [])

    return [
        ModelInfo(
            id=model.get("id", ""),
            name=model.get("name", ""),
            context_window=model.get("context_window"),
            cost_per_1k_input=model.get("cost_per_1k_input"),
            cost_per_1k_output=model.get("cost_per_1k_output")
        )
        for model in models
    ]


@router.post("/test-connection", response_model=TestConnectionResponse)
async def test_connection(request: TestConnectionRequest):
    """Test connection to an LLM provider."""
    try:
        messages = [{"role": "user", "content": request.test_prompt}]
        additional_params = {}
        if request.api_key:
            additional_params["api_key"] = request.api_key
        if request.base_url:
            additional_params["base_url"] = request.base_url

        response = await send_llm_request(
            provider=request.provider,
            model=request.model,
            messages=messages,
            temperature=0.7,
            max_tokens=100,
            **additional_params
        )

        return TestConnectionResponse(
            success=True,
            message="Connection successful",
            response_text=response.get("response_text", ""),
            latency=response.get("latency"),
            error=None
        )

    except Exception as e:
        return TestConnectionResponse(
            success=False,
            message="Connection failed",
            response_text=None,
            latency=None,
            error=str(e)
        )


@router.get("/formats/list")
def list_request_formats():
    """Get list of supported request formats."""
    config = load_providers_config()
    return config.get("request_formats", {})


@router.get("/auth-types/list")
def list_auth_types():
    """Get list of supported authentication types."""
    return {
        "bearer": {
            "description": "Bearer token in Authorization header",
            "header": "Authorization",
            "format": "Bearer {token}",
            "used_by": ["OpenAI", "OpenRouter", "Cohere", "Mistral"]
        },
        "x-api-key": {
            "description": "API key in custom header",
            "header": "x-api-key",
            "format": "{token}",
            "used_by": ["Anthropic"]
        },
        "query_param": {
            "description": "API key as query parameter",
            "param": "key",
            "format": "?key={token}",
            "used_by": ["Google"]
        },
        "flexible": {
            "description": "Custom authentication configuration",
            "used_by": ["Custom endpoints"]
        }
    }
