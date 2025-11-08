"""
Pydantic Models for API Request/Response Validation

This module defines Pydantic models used for validating API requests and
formatting API responses in the PromptQA application.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field, field_validator, ConfigDict


# Configuration Models

class ProviderConfig(BaseModel):
    """Configuration for an LLM provider."""
    provider: str = Field(..., description="Provider name (openai, anthropic, google, etc.)")
    api_key: Optional[str] = Field(None, description="API key (if not using environment variable)")
    base_url: Optional[str] = Field(None, description="Custom base URL for API endpoint")
    organization: Optional[str] = Field(None, description="Organization ID (if applicable)")
    additional_headers: Optional[Dict[str, str]] = Field(None, description="Additional HTTP headers")

    model_config = ConfigDict(extra="allow")


class ModelConfig(BaseModel):
    """Configuration for a specific model."""
    provider: str = Field(..., description="Provider name")
    model: str = Field(..., description="Model identifier")
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0, description="Sampling temperature")
    max_tokens: Optional[int] = Field(None, gt=0, description="Maximum tokens to generate")
    top_p: Optional[float] = Field(None, ge=0.0, le=1.0, description="Nucleus sampling parameter")
    additional_params: Optional[Dict[str, Any]] = Field(None, description="Additional model parameters")


# Evaluation Models

class EvaluationCriterion(BaseModel):
    """A single evaluation criterion."""
    name: str = Field(..., description="Name of the criterion")
    description: str = Field(..., description="Description of what this criterion evaluates")
    weight: Optional[float] = Field(1.0, ge=0.0, description="Weight of this criterion in overall score")

    model_config = ConfigDict(extra="forbid")


class EvaluationConfig(BaseModel):
    """Configuration for test evaluation."""
    type: Literal["criteria", "expected_output", "none"] = Field(
        ...,
        description="Type of evaluation to perform"
    )
    model_provider: Optional[str] = Field(None, description="Provider for evaluation model")
    model: Optional[str] = Field(None, description="Model to use for evaluation")
    expected_output: Optional[str] = Field(None, description="Expected output (for expected_output type)")
    criteria: Optional[List[EvaluationCriterion]] = Field(None, description="Evaluation criteria")
    preset: Optional[str] = Field(None, description="Preset criteria template name")

    @field_validator("criteria", "model", "model_provider")
    @classmethod
    def validate_criteria_evaluation(cls, v, info):
        """Validate that criteria are provided for criteria-based evaluation."""
        if info.data.get("type") == "criteria":
            if info.field_name == "criteria" and not v and not info.data.get("preset"):
                raise ValueError("Either 'criteria' or 'preset' must be provided for criteria-based evaluation")
            if info.field_name in ["model", "model_provider"] and not v:
                raise ValueError(f"'{info.field_name}' is required for criteria-based evaluation")
        return v

    @field_validator("expected_output", "model", "model_provider")
    @classmethod
    def validate_expected_output_evaluation(cls, v, info):
        """Validate that expected_output is provided for expected_output evaluation."""
        if info.data.get("type") == "expected_output":
            if info.field_name == "expected_output" and not v:
                raise ValueError("'expected_output' is required for expected_output evaluation")
            if info.field_name in ["model", "model_provider"] and not v:
                raise ValueError(f"'{info.field_name}' is required for expected_output evaluation")
        return v

    model_config = ConfigDict(extra="forbid")


# Test Case Models

class ConversationMessage(BaseModel):
    """A single message in conversation history."""
    role: Literal["system", "user", "assistant"] = Field(..., description="Message role")
    content: str = Field(..., description="Message content")

    model_config = ConfigDict(extra="forbid")


class TestCaseCreate(BaseModel):
    """Request model for creating a new test case."""
    name: str = Field(..., min_length=1, max_length=255, description="Test case name")
    description: Optional[str] = Field(None, description="Test case description")
    type: str = Field(default="single", description="Test type (single, comparison, etc.)")
    provider: str = Field(..., description="LLM provider")
    model: str = Field(..., description="Model identifier")
    system_prompt: Optional[str] = Field(None, description="System prompt")
    global_prompt: Optional[str] = Field(None, description="Global prompt context")
    conversation_history: Optional[List[ConversationMessage]] = Field(None, description="Previous messages")
    prompt: str = Field(..., min_length=1, description="Test prompt")
    runs: int = Field(default=1, ge=1, le=100, description="Number of test runs")
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0, description="Sampling temperature")
    max_tokens: Optional[int] = Field(None, gt=0, description="Maximum tokens")
    top_p: Optional[float] = Field(None, ge=0.0, le=1.0, description="Top-p sampling")
    additional_params: Optional[Dict[str, Any]] = Field(None, description="Additional parameters")
    evaluation: Optional[EvaluationConfig] = Field(None, description="Evaluation configuration")
    tags: Optional[List[str]] = Field(None, description="Tags for organization")

    model_config = ConfigDict(extra="forbid")


class TestCaseUpdate(BaseModel):
    """Request model for updating an existing test case."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    type: Optional[str] = None
    provider: Optional[str] = None
    model: Optional[str] = None
    system_prompt: Optional[str] = None
    global_prompt: Optional[str] = None
    conversation_history: Optional[List[ConversationMessage]] = None
    prompt: Optional[str] = Field(None, min_length=1)
    runs: Optional[int] = Field(None, ge=1, le=100)
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(None, gt=0)
    top_p: Optional[float] = Field(None, ge=0.0, le=1.0)
    additional_params: Optional[Dict[str, Any]] = None
    evaluation: Optional[EvaluationConfig] = None
    tags: Optional[List[str]] = None

    model_config = ConfigDict(extra="forbid")


class TestCaseResponse(BaseModel):
    """Response model for test case data."""
    id: int
    name: str
    description: Optional[str] = None
    type: str
    provider: str
    model: str
    system_prompt: Optional[str] = None
    global_prompt: Optional[str] = None
    conversation_history: Optional[List[Dict[str, str]]] = None
    prompt: str
    runs: int
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    top_p: Optional[float] = None
    additional_params: Optional[Dict[str, Any]] = None
    evaluation_type: str
    evaluation_model_provider: Optional[str] = None
    evaluation_model: Optional[str] = None
    expected_output: Optional[str] = None
    evaluation_criteria: Optional[List[Dict[str, Any]]] = None
    evaluation_preset: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    tags: Optional[List[str]] = None

    model_config = ConfigDict(from_attributes=True)


# Test Execution Models

class TestRunRequest(BaseModel):
    """Request model for running a test."""
    test_case_id: int = Field(..., description="ID of test case to run")
    override_runs: Optional[int] = Field(None, ge=1, le=100, description="Override number of runs")
    override_params: Optional[Dict[str, Any]] = Field(None, description="Override model parameters")
    async_execution: bool = Field(default=False, description="Run asynchronously")

    model_config = ConfigDict(extra="forbid")


class RunResponseDetail(BaseModel):
    """Detailed response for a single test run."""
    run_number: int
    success: bool
    response_text: Optional[str] = None
    latency: Optional[float] = None
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None
    cost: Optional[float] = None
    evaluation_score: Optional[float] = None
    evaluation_details: Optional[Dict[str, Any]] = None
    evaluation_feedback: Optional[str] = None
    error_message: Optional[str] = None
    error_type: Optional[str] = None
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)


class ResultResponse(BaseModel):
    """Response model for test result data."""
    id: int
    test_case_id: int
    status: str
    execution_date: datetime
    completed_at: Optional[datetime] = None
    total_runs: int
    successful_runs: int
    failed_runs: int
    avg_latency: Optional[float] = None
    min_latency: Optional[float] = None
    max_latency: Optional[float] = None
    total_latency: Optional[float] = None
    avg_prompt_tokens: Optional[float] = None
    avg_completion_tokens: Optional[float] = None
    avg_total_tokens: Optional[float] = None
    total_prompt_tokens: Optional[int] = None
    total_completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None
    avg_cost: Optional[float] = None
    total_cost: Optional[float] = None
    avg_evaluation_score: Optional[float] = None
    min_evaluation_score: Optional[float] = None
    max_evaluation_score: Optional[float] = None
    evaluation_breakdown: Optional[Dict[str, Any]] = None
    consistency_score: Optional[float] = None
    response_diversity: Optional[float] = None
    error_message: Optional[str] = None
    run_responses: Optional[List[RunResponseDetail]] = None

    model_config = ConfigDict(from_attributes=True)


class TestRunResponse(BaseModel):
    """Response model for test execution."""
    result_id: int
    status: str
    message: str
    result: Optional[ResultResponse] = None

    model_config = ConfigDict(extra="allow")


# List Response Models

class TestCaseListResponse(BaseModel):
    """Response model for list of test cases."""
    total: int
    test_cases: List[TestCaseResponse]

    model_config = ConfigDict(extra="forbid")


class ResultListResponse(BaseModel):
    """Response model for list of results."""
    total: int
    results: List[ResultResponse]

    model_config = ConfigDict(extra="forbid")


# Provider and Model Information

class ProviderInfo(BaseModel):
    """Information about a provider."""
    name: str
    display_name: str
    supported_features: List[str]
    requires_api_key: bool
    supports_streaming: bool
    base_url: Optional[str] = None

    model_config = ConfigDict(extra="allow")


class ModelInfo(BaseModel):
    """Information about a specific model."""
    id: str
    provider: str
    display_name: str
    context_window: Optional[int] = None
    max_output_tokens: Optional[int] = None
    input_cost_per_million: Optional[float] = None
    output_cost_per_million: Optional[float] = None
    supports_system_prompt: bool = True
    supports_function_calling: bool = False

    model_config = ConfigDict(extra="allow")


class ProviderListResponse(BaseModel):
    """Response model for list of providers."""
    providers: List[ProviderInfo]

    model_config = ConfigDict(extra="forbid")


class ModelListResponse(BaseModel):
    """Response model for list of models."""
    models: List[ModelInfo]

    model_config = ConfigDict(extra="forbid")


# Error Response

class ErrorResponse(BaseModel):
    """Standard error response."""
    error: str
    detail: Optional[str] = None
    code: Optional[str] = None

    model_config = ConfigDict(extra="allow")
