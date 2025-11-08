"""
Evaluation Routes

This module provides API endpoints for evaluation configuration including
preview, presets, and validation of evaluation settings.
"""

from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from fastapi import status as http_status
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from api.dependencies import get_database, get_evaluation_service
from services.evaluation_service import EvaluationService
from models.pydantic_models import EvaluationConfig, EvaluationCriterion


router = APIRouter(prefix="/api/evaluation", tags=["Evaluation"])


# Request/Response models
class PreviewEvaluationRequest(BaseModel):
    """Request model for previewing evaluation prompt."""
    prompt: str = Field(..., description="Test prompt")
    response: str = Field(..., description="Sample response to evaluate")
    evaluation_type: str = Field(..., description="Evaluation type (criteria, expected_output)")
    expected_output: Optional[str] = Field(None, description="Expected output (for expected_output type)")
    criteria: Optional[List[EvaluationCriterion]] = Field(None, description="Evaluation criteria")
    preset: Optional[str] = Field(None, description="Preset name")

    class Config:
        extra = "forbid"


class PreviewEvaluationResponse(BaseModel):
    """Response model for evaluation preview."""
    evaluation_prompt: str
    evaluation_type: str
    criteria_count: Optional[int] = None
    estimated_tokens: Optional[int] = None


class ValidateEvaluationRequest(BaseModel):
    """Request model for validating evaluation configuration."""
    evaluation_config: EvaluationConfig

    class Config:
        extra = "forbid"


class ValidateEvaluationResponse(BaseModel):
    """Response model for evaluation validation."""
    valid: bool
    errors: Optional[List[str]] = None
    warnings: Optional[List[str]] = None
    message: str


class PresetInfo(BaseModel):
    """Information about an evaluation preset."""
    name: str
    display_name: str
    criteria_count: int
    criteria: List[Dict[str, Any]]


@router.post("/preview", response_model=PreviewEvaluationResponse)
def preview_evaluation_prompt(
    request: PreviewEvaluationRequest,
    service: EvaluationService = Depends(get_evaluation_service)
):
    """
    Preview the evaluation prompt that will be sent to the LLM.

    Generates and returns the actual prompt that will be used for evaluation,
    allowing users to review and understand how their criteria will be applied.

    Request Body:
        - prompt: Original test prompt
        - response: Sample response to evaluate
        - evaluation_type: Type of evaluation (criteria, expected_output)
        - expected_output: Expected output (if using expected_output type)
        - criteria: List of criteria (if using criteria type)
        - preset: Preset name (if using preset criteria)

    Returns:
        Preview object with the generated prompt

    Example:
        POST /api/evaluation/preview
        {
            "prompt": "Translate 'Hello' to Spanish",
            "response": "Hola",
            "evaluation_type": "criteria",
            "preset": "translation_quality"
        }

        Response:
        {
            "evaluation_prompt": "You are evaluating a response...",
            "evaluation_type": "criteria",
            "criteria_count": 5,
            "estimated_tokens": 250
        }
    """
    try:
        from config.evaluation_prompts import (
            get_criteria_prompt,
            get_expected_output_prompt,
            get_preset_criteria
        )

        evaluation_prompt = ""
        criteria_count = None

        if request.evaluation_type == "criteria":
            # Get criteria from preset or request
            if request.preset:
                try:
                    criteria = get_preset_criteria(request.preset)
                except KeyError:
                    raise HTTPException(
                        status_code=http_status.HTTP_400_BAD_REQUEST,
                        detail=f"Unknown preset: {request.preset}"
                    )
            elif request.criteria:
                criteria = [
                    {
                        "name": c.name,
                        "description": c.description,
                        "weight": c.weight
                    }
                    for c in request.criteria
                ]
            else:
                raise HTTPException(
                    status_code=http_status.HTTP_400_BAD_REQUEST,
                    detail="Either 'criteria' or 'preset' must be provided for criteria-based evaluation"
                )

            evaluation_prompt = get_criteria_prompt(
                criteria=criteria,
                prompt=request.prompt,
                response=request.response
            )
            criteria_count = len(criteria)

        elif request.evaluation_type == "expected_output":
            if not request.expected_output:
                raise HTTPException(
                    status_code=http_status.HTTP_400_BAD_REQUEST,
                    detail="'expected_output' is required for expected_output evaluation"
                )

            evaluation_prompt = get_expected_output_prompt(
                prompt=request.prompt,
                expected_output=request.expected_output,
                response=request.response
            )

        else:
            raise HTTPException(
                status_code=http_status.HTTP_400_BAD_REQUEST,
                detail=f"Unknown evaluation type: {request.evaluation_type}"
            )

        # Estimate tokens (rough approximation: 1 token ~= 4 characters)
        estimated_tokens = len(evaluation_prompt) // 4

        return PreviewEvaluationResponse(
            evaluation_prompt=evaluation_prompt,
            evaluation_type=request.evaluation_type,
            criteria_count=criteria_count,
            estimated_tokens=estimated_tokens
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate preview: {str(e)}"
        )


@router.get("/presets", response_model=List[PresetInfo])
def get_evaluation_presets(
    service: EvaluationService = Depends(get_evaluation_service)
):
    """
    Get list of available evaluation preset templates.

    Returns all predefined evaluation criterion templates that can be
    used for common evaluation scenarios.

    Returns:
        List of preset information objects

    Example:
        GET /api/evaluation/presets

        Response:
        [
            {
                "name": "general_quality",
                "display_name": "General Quality",
                "criteria_count": 5,
                "criteria": [
                    {
                        "name": "Relevance",
                        "description": "Response addresses the prompt",
                        "weight": 1.0
                    },
                    ...
                ]
            },
            ...
        ]
    """
    try:
        presets = service.get_available_presets()
        return [PresetInfo(**preset) for preset in presets]

    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get presets: {str(e)}"
        )


@router.get("/presets/{preset_name}")
def get_preset_details(
    preset_name: str,
    service: EvaluationService = Depends(get_evaluation_service)
):
    """
    Get detailed information about a specific preset.

    Retrieves the complete criteria list and configuration for a
    specific evaluation preset.

    Args:
        preset_name: Name of the preset

    Returns:
        Preset details with all criteria

    Raises:
        HTTPException 404: If preset not found

    Example:
        GET /api/evaluation/presets/translation_quality

        Response:
        {
            "name": "translation_quality",
            "display_name": "Translation Quality",
            "criteria": [
                {
                    "name": "Accuracy",
                    "description": "Translation is semantically accurate",
                    "weight": 2.0
                },
                ...
            ]
        }
    """
    try:
        criteria = service.get_preset_criteria(preset_name)

        return {
            "name": preset_name,
            "display_name": preset_name.replace("_", " ").title(),
            "criteria": criteria
        }

    except ValueError as e:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get preset details: {str(e)}"
        )


@router.post("/validate", response_model=ValidateEvaluationResponse)
def validate_evaluation_config(
    request: ValidateEvaluationRequest,
    service: EvaluationService = Depends(get_evaluation_service)
):
    """
    Validate an evaluation configuration.

    Checks if the provided evaluation configuration is valid and complete,
    returning any errors or warnings.

    Request Body:
        - evaluation_config: Complete evaluation configuration

    Returns:
        Validation result with any errors or warnings

    Example:
        POST /api/evaluation/validate
        {
            "evaluation_config": {
                "type": "criteria",
                "model_provider": "openai",
                "model": "gpt-4",
                "preset": "general_quality"
            }
        }

        Response:
        {
            "valid": true,
            "errors": null,
            "warnings": null,
            "message": "Evaluation configuration is valid"
        }
    """
    try:
        config = request.evaluation_config

        # Convert Pydantic model to dict for validation
        criteria = None
        if config.criteria:
            criteria = [
                {
                    "name": c.name,
                    "description": c.description,
                    "weight": c.weight
                }
                for c in config.criteria
            ]

        # Validate configuration
        is_valid, error_message = service.validate_evaluation_config(
            evaluation_type=config.type,
            expected_output=config.expected_output,
            criteria=criteria,
            preset=config.preset,
            evaluation_model_provider=config.model_provider,
            evaluation_model=config.model
        )

        errors = []
        warnings = []

        if not is_valid:
            errors.append(error_message)

        # Add warnings for common issues
        if config.type == "criteria" and criteria:
            total_weight = sum(c.get("weight", 1.0) for c in criteria)
            if abs(total_weight - len(criteria)) > 0.01:  # Weights are not all 1.0
                warnings.append(
                    f"Criteria have custom weights (total: {total_weight}). "
                    "Scores will be weighted accordingly."
                )

        if config.type != "none" and not config.model_provider:
            errors.append("evaluation_model_provider is required for evaluation")

        if config.type != "none" and not config.model:
            errors.append("evaluation_model is required for evaluation")

        message = "Evaluation configuration is valid" if is_valid else "Validation failed"

        return ValidateEvaluationResponse(
            valid=is_valid and len(errors) == 0,
            errors=errors if errors else None,
            warnings=warnings if warnings else None,
            message=message
        )

    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Validation failed: {str(e)}"
        )


@router.get("/criteria/examples")
def get_criteria_examples():
    """
    Get example evaluation criteria for reference.

    Returns example criteria that can be used as templates for
    creating custom evaluation configurations.

    Returns:
        List of example criteria objects

    Example:
        GET /api/evaluation/criteria/examples

        Response:
        [
            {
                "name": "Relevance",
                "description": "The response directly addresses the prompt and stays on topic",
                "weight": 1.0,
                "use_case": "General purpose"
            },
            {
                "name": "Accuracy",
                "description": "Information provided is factually correct and verifiable",
                "weight": 2.0,
                "use_case": "Factual content"
            },
            ...
        ]
    """
    return [
        {
            "name": "Relevance",
            "description": "The response directly addresses the prompt and stays on topic",
            "weight": 1.0,
            "use_case": "General purpose"
        },
        {
            "name": "Accuracy",
            "description": "Information provided is factually correct and verifiable",
            "weight": 2.0,
            "use_case": "Factual content"
        },
        {
            "name": "Completeness",
            "description": "The response covers all aspects requested in the prompt",
            "weight": 1.0,
            "use_case": "Comprehensive answers"
        },
        {
            "name": "Clarity",
            "description": "The response is clear, well-structured, and easy to understand",
            "weight": 1.0,
            "use_case": "Communication quality"
        },
        {
            "name": "Conciseness",
            "description": "The response is appropriately brief without unnecessary information",
            "weight": 1.0,
            "use_case": "Efficient communication"
        },
        {
            "name": "Tone",
            "description": "The response maintains appropriate tone and professionalism",
            "weight": 1.0,
            "use_case": "Style and voice"
        },
        {
            "name": "Creativity",
            "description": "The response shows originality and creative thinking",
            "weight": 1.0,
            "use_case": "Creative tasks"
        },
        {
            "name": "Technical Accuracy",
            "description": "Technical details and terminology are used correctly",
            "weight": 2.0,
            "use_case": "Technical content"
        }
    ]


@router.get("/methods/list")
def list_evaluation_methods():
    """
    Get list of available evaluation methods.

    Returns information about different evaluation strategies supported
    by the system.

    Returns:
        Dictionary of evaluation method information

    Example:
        GET /api/evaluation/methods/list

        Response:
        {
            "criteria": {
                "name": "Criteria-Based Evaluation",
                "description": "Evaluate based on custom criteria",
                "requires": ["criteria or preset", "evaluation_model"]
            },
            "expected_output": {
                "name": "Expected Output Comparison",
                "description": "Compare against expected output",
                "requires": ["expected_output", "evaluation_model"]
            },
            "none": {
                "name": "No Evaluation",
                "description": "Run tests without evaluation",
                "requires": []
            }
        }
    """
    return {
        "criteria": {
            "name": "Criteria-Based Evaluation",
            "description": "Evaluates responses based on custom criteria using an LLM as judge. "
                         "Supports preset criteria templates or custom criteria with weights.",
            "requires": ["criteria or preset", "evaluation_model"],
            "output": "Individual scores for each criterion plus overall weighted score",
            "best_for": "Comprehensive quality assessment with multiple dimensions"
        },
        "expected_output": {
            "name": "Expected Output Comparison",
            "description": "Compares the response against an expected output using semantic similarity, "
                         "completeness, accuracy, and format adherence metrics.",
            "requires": ["expected_output", "evaluation_model"],
            "output": "Scores for semantic similarity, completeness, accuracy, and format adherence",
            "best_for": "Tasks with known correct answers or specific expected outputs"
        },
        "none": {
            "name": "No Evaluation",
            "description": "Runs tests without LLM-based evaluation. Still collects latency, "
                         "token usage, cost, and consistency metrics.",
            "requires": [],
            "output": "Performance metrics only (no quality scores)",
            "best_for": "Performance testing or when evaluation is not needed"
        }
    }
