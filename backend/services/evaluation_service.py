"""
Evaluation Service for LLM-as-Judge Response Evaluation

This module provides the EvaluationService class for evaluating LLM responses
using criteria-based, expected output, and self-evaluation modes.
"""

import json
import asyncio
from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session

from services.llm_service import send_llm_request
from config.evaluation_prompts import (
    get_criteria_prompt,
    get_expected_output_prompt,
    get_preset_criteria,
    PRESET_CRITERIA_TEMPLATES
)
from utils.similarity import calculate_average_similarity_to_reference


class EvaluationService:
    """
    Service for evaluating LLM responses using various evaluation strategies.

    This service implements the LLM-as-Judge pattern, where an LLM is used to
    evaluate the quality of responses from another LLM based on various criteria.
    """

    def __init__(self, db: Session):
        """
        Initialize the evaluation service.

        Args:
            db: Database session for any needed queries
        """
        self.db = db

    async def evaluate_response(
        self,
        response: str,
        prompt: str,
        evaluation_type: str,
        evaluation_model_provider: str,
        evaluation_model: str,
        expected_output: Optional[str] = None,
        criteria: Optional[List[Dict[str, Any]]] = None,
        preset: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Evaluate a single response using the specified evaluation method.

        Args:
            response: The LLM response to evaluate
            prompt: The original prompt that generated the response
            evaluation_type: Type of evaluation (criteria, expected_output, none)
            evaluation_model_provider: Provider for evaluation model
            evaluation_model: Model to use for evaluation
            expected_output: Expected output for comparison (expected_output type)
            criteria: List of evaluation criteria (criteria type)
            preset: Preset criteria name (criteria type)

        Returns:
            Dictionary containing:
                - score: Overall evaluation score (0-10)
                - details: Detailed evaluation breakdown
                - feedback: Text feedback/explanation

        Raises:
            ValueError: If evaluation configuration is invalid
            Exception: If evaluation fails
        """
        if evaluation_type == "none":
            return {
                "score": None,
                "details": None,
                "feedback": "No evaluation configured"
            }

        if evaluation_type == "criteria":
            return await self._evaluate_criteria_based(
                response=response,
                prompt=prompt,
                evaluation_model_provider=evaluation_model_provider,
                evaluation_model=evaluation_model,
                criteria=criteria,
                preset=preset
            )

        elif evaluation_type == "expected_output":
            return await self._evaluate_expected_output(
                response=response,
                prompt=prompt,
                expected_output=expected_output,
                evaluation_model_provider=evaluation_model_provider,
                evaluation_model=evaluation_model
            )

        else:
            raise ValueError(f"Unknown evaluation type: {evaluation_type}")

    async def evaluate_batch(
        self,
        responses: List[str],
        prompt: str,
        evaluation_type: str,
        evaluation_model_provider: str,
        evaluation_model: str,
        expected_output: Optional[str] = None,
        criteria: Optional[List[Dict[str, Any]]] = None,
        preset: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Evaluate multiple responses in parallel.

        Args:
            responses: List of LLM responses to evaluate
            prompt: The original prompt
            evaluation_type: Type of evaluation
            evaluation_model_provider: Provider for evaluation model
            evaluation_model: Model to use for evaluation
            expected_output: Expected output (if applicable)
            criteria: Evaluation criteria (if applicable)
            preset: Preset criteria name (if applicable)

        Returns:
            List of evaluation result dictionaries
        """
        if evaluation_type == "none":
            return [
                {"score": None, "details": None, "feedback": "No evaluation configured"}
                for _ in responses
            ]

        # Create evaluation tasks for all responses
        tasks = [
            self.evaluate_response(
                response=response,
                prompt=prompt,
                evaluation_type=evaluation_type,
                evaluation_model_provider=evaluation_model_provider,
                evaluation_model=evaluation_model,
                expected_output=expected_output,
                criteria=criteria,
                preset=preset
            )
            for response in responses
        ]

        # Execute evaluations in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Handle exceptions
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append({
                    "score": None,
                    "details": {"error": str(result)},
                    "feedback": f"Evaluation failed: {str(result)}"
                })
            else:
                processed_results.append(result)

        return processed_results

    async def _evaluate_criteria_based(
        self,
        response: str,
        prompt: str,
        evaluation_model_provider: str,
        evaluation_model: str,
        criteria: Optional[List[Dict[str, Any]]] = None,
        preset: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Evaluate response based on criteria.

        Args:
            response: Response to evaluate
            prompt: Original prompt
            evaluation_model_provider: Evaluation model provider
            evaluation_model: Evaluation model
            criteria: List of criteria dictionaries
            preset: Preset criteria name

        Returns:
            Evaluation result dictionary
        """
        # Get criteria (from preset or provided criteria)
        if preset:
            try:
                evaluation_criteria = get_preset_criteria(preset)
            except KeyError:
                raise ValueError(f"Unknown preset: {preset}")
        elif criteria:
            evaluation_criteria = criteria
        else:
            raise ValueError("Either 'criteria' or 'preset' must be provided for criteria-based evaluation")

        # Build evaluation prompt
        eval_prompt = get_criteria_prompt(
            criteria=evaluation_criteria,
            prompt=prompt,
            response=response
        )

        # Send evaluation request
        messages = [{"role": "user", "content": eval_prompt}]

        try:
            eval_response = await send_llm_request(
                provider=evaluation_model_provider,
                model=evaluation_model,
                messages=messages,
                temperature=0.3,  # Lower temperature for more consistent evaluation
                max_tokens=2000
            )

            # Parse JSON response
            eval_text = eval_response.get("response_text", "")
            eval_data = self._parse_json_response(eval_text)

            # Extract evaluation results
            evaluations = eval_data.get("evaluations", [])
            overall_score = eval_data.get("overall_score", 0)
            overall_feedback = eval_data.get("overall_feedback", "")

            # Calculate weighted score if weights are provided
            if evaluations and any(c.get("weight", 1.0) != 1.0 for c in evaluation_criteria):
                overall_score = self._calculate_weighted_score(evaluations, evaluation_criteria)

            return {
                "score": overall_score,
                "details": {
                    "evaluations": evaluations,
                    "criteria_used": evaluation_criteria
                },
                "feedback": overall_feedback
            }

        except Exception as e:
            raise Exception(f"Criteria-based evaluation failed: {str(e)}")

    async def _evaluate_expected_output(
        self,
        response: str,
        prompt: str,
        expected_output: str,
        evaluation_model_provider: str,
        evaluation_model: str
    ) -> Dict[str, Any]:
        """
        Evaluate response against expected output.

        Args:
            response: Response to evaluate
            prompt: Original prompt
            expected_output: Expected output to compare against
            evaluation_model_provider: Evaluation model provider
            evaluation_model: Evaluation model

        Returns:
            Evaluation result dictionary
        """
        if not expected_output:
            raise ValueError("'expected_output' is required for expected_output evaluation")

        # Build evaluation prompt
        eval_prompt = get_expected_output_prompt(
            prompt=prompt,
            expected_output=expected_output,
            response=response
        )

        # Send evaluation request
        messages = [{"role": "user", "content": eval_prompt}]

        try:
            eval_response = await send_llm_request(
                provider=evaluation_model_provider,
                model=evaluation_model,
                messages=messages,
                temperature=0.3,
                max_tokens=2000
            )

            # Parse JSON response
            eval_text = eval_response.get("response_text", "")
            eval_data = self._parse_json_response(eval_text)

            # Extract metrics
            semantic_similarity = eval_data.get("semantic_similarity", 0)
            completeness = eval_data.get("completeness", 0)
            accuracy = eval_data.get("accuracy", 0)
            format_adherence = eval_data.get("format_adherence", 0)
            overall_score = eval_data.get("overall_score", 0)
            differences = eval_data.get("differences", [])
            feedback = eval_data.get("feedback", "")

            # Also calculate text similarity as a backup metric
            text_similarity = calculate_average_similarity_to_reference(
                responses=[response],
                reference=expected_output,
                method="cosine"
            )

            return {
                "score": overall_score,
                "details": {
                    "semantic_similarity": semantic_similarity,
                    "completeness": completeness,
                    "accuracy": accuracy,
                    "format_adherence": format_adherence,
                    "text_similarity": text_similarity * 10,  # Scale to 0-10
                    "differences": differences
                },
                "feedback": feedback
            }

        except Exception as e:
            raise Exception(f"Expected output evaluation failed: {str(e)}")

    def _parse_json_response(self, response_text: str) -> Dict[str, Any]:
        """
        Parse JSON from LLM response.

        Handles common issues like markdown code blocks and extra text.

        Args:
            response_text: Raw response text

        Returns:
            Parsed JSON dictionary

        Raises:
            ValueError: If JSON cannot be parsed
        """
        # Remove markdown code blocks if present
        text = response_text.strip()

        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]

        if text.endswith("```"):
            text = text[:-3]

        text = text.strip()

        # Try to find JSON object
        try:
            # Try direct parsing first
            return json.loads(text)
        except json.JSONDecodeError:
            # Try to extract JSON from text
            start_idx = text.find("{")
            end_idx = text.rfind("}") + 1

            if start_idx >= 0 and end_idx > start_idx:
                json_text = text[start_idx:end_idx]
                try:
                    return json.loads(json_text)
                except json.JSONDecodeError:
                    pass

            raise ValueError(f"Could not parse JSON from response: {response_text[:200]}...")

    def _calculate_weighted_score(
        self,
        evaluations: List[Dict[str, Any]],
        criteria: List[Dict[str, Any]]
    ) -> float:
        """
        Calculate weighted average score from evaluations.

        Args:
            evaluations: List of evaluation results with scores
            criteria: List of criteria with weights

        Returns:
            Weighted average score (0-10)
        """
        # Create mapping of criterion name to weight
        weight_map = {c["name"]: c.get("weight", 1.0) for c in criteria}

        total_weighted_score = 0.0
        total_weight = 0.0

        for evaluation in evaluations:
            criterion_name = evaluation.get("criterion", "")
            score = evaluation.get("score", 0)
            weight = weight_map.get(criterion_name, 1.0)

            total_weighted_score += score * weight
            total_weight += weight

        if total_weight == 0:
            return 0.0

        return total_weighted_score / total_weight

    def get_available_presets(self) -> List[Dict[str, Any]]:
        """
        Get list of available evaluation presets.

        Returns:
            List of preset information dictionaries
        """
        presets = []
        for preset_name, criteria in PRESET_CRITERIA_TEMPLATES.items():
            presets.append({
                "name": preset_name,
                "display_name": preset_name.replace("_", " ").title(),
                "criteria_count": len(criteria),
                "criteria": criteria
            })
        return presets

    def get_preset_criteria(self, preset_name: str) -> List[Dict[str, Any]]:
        """
        Get criteria for a specific preset.

        Args:
            preset_name: Name of the preset

        Returns:
            List of criteria dictionaries

        Raises:
            ValueError: If preset not found
        """
        try:
            return get_preset_criteria(preset_name)
        except KeyError:
            raise ValueError(
                f"Preset '{preset_name}' not found. Available presets: "
                f"{', '.join(PRESET_CRITERIA_TEMPLATES.keys())}"
            )

    async def evaluate_with_self_consistency(
        self,
        responses: List[str],
        prompt: str,
        evaluation_model_provider: str,
        evaluation_model: str,
        method: str = "cosine"
    ) -> Dict[str, Any]:
        """
        Evaluate response consistency across multiple runs.

        This uses similarity metrics rather than LLM-as-Judge.

        Args:
            responses: List of responses to evaluate
            prompt: Original prompt
            evaluation_model_provider: Provider (for consistency with other methods)
            evaluation_model: Model (for consistency with other methods)
            method: Similarity method (cosine, jaccard, levenshtein)

        Returns:
            Dictionary with consistency metrics
        """
        from utils.similarity import (
            calculate_consistency_score,
            calculate_diversity_score,
            calculate_response_similarity_matrix,
            find_most_similar_pair,
            find_most_different_pair
        )

        if len(responses) < 2:
            return {
                "consistency_score": 1.0,
                "diversity_score": 0.0,
                "message": "Only one response - perfect consistency"
            }

        consistency = calculate_consistency_score(responses, method)
        diversity = calculate_diversity_score(responses, method)
        similarity_matrix = calculate_response_similarity_matrix(responses, method)
        most_similar = find_most_similar_pair(responses, method)
        most_different = find_most_different_pair(responses, method)

        return {
            "consistency_score": consistency,
            "diversity_score": diversity,
            "similarity_matrix": similarity_matrix,
            "most_similar_pair": {
                "indices": [most_similar[0], most_similar[1]],
                "similarity": most_similar[2]
            },
            "most_different_pair": {
                "indices": [most_different[0], most_different[1]],
                "similarity": most_different[2]
            },
            "num_responses": len(responses)
        }

    def validate_evaluation_config(
        self,
        evaluation_type: str,
        expected_output: Optional[str] = None,
        criteria: Optional[List[Dict[str, Any]]] = None,
        preset: Optional[str] = None,
        evaluation_model_provider: Optional[str] = None,
        evaluation_model: Optional[str] = None
    ) -> tuple[bool, Optional[str]]:
        """
        Validate evaluation configuration.

        Args:
            evaluation_type: Type of evaluation
            expected_output: Expected output (if applicable)
            criteria: Evaluation criteria (if applicable)
            preset: Preset name (if applicable)
            evaluation_model_provider: Evaluation model provider
            evaluation_model: Evaluation model

        Returns:
            Tuple of (is_valid, error_message)
        """
        if evaluation_type == "none":
            return True, None

        if evaluation_type not in ["criteria", "expected_output"]:
            return False, f"Unknown evaluation type: {evaluation_type}"

        if evaluation_type in ["criteria", "expected_output"]:
            if not evaluation_model_provider:
                return False, "evaluation_model_provider is required"
            if not evaluation_model:
                return False, "evaluation_model is required"

        if evaluation_type == "criteria":
            if not criteria and not preset:
                return False, "Either 'criteria' or 'preset' must be provided"
            if preset and preset not in PRESET_CRITERIA_TEMPLATES:
                return False, f"Unknown preset: {preset}"

        if evaluation_type == "expected_output":
            if not expected_output:
                return False, "'expected_output' is required"

        return True, None
