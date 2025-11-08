"""
Test Runner Service for Test Execution Orchestration

This module provides the TestRunner class that orchestrates test execution,
including parallel async runs, metric calculation, and result storage.
"""

import asyncio
from datetime import datetime
from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session

from models.database_models import (
    TestCase,
    TestResult,
    TestRunResponse,
    TestStatus,
    EvaluationType
)
from services.llm_service import send_llm_request, prepare_messages_from_test_case
from services.evaluation_service import EvaluationService
from utils.cost_calculator import calculate_cost
from utils.similarity import calculate_consistency_score, calculate_diversity_score


class TestRunner:
    """
    Test execution orchestration service.

    This service handles executing test cases with multiple runs, collecting responses,
    calculating aggregate metrics, and storing results in the database.
    """

    def __init__(self, db: Session):
        """
        Initialize the test runner.

        Args:
            db: Database session for storing results
        """
        self.db = db
        self.evaluation_service = EvaluationService(db)

    async def run_test(
        self,
        test_case_id: int,
        override_runs: Optional[int] = None,
        override_params: Optional[Dict[str, Any]] = None
    ) -> TestResult:
        """
        Execute a test case with multiple runs and store results.

        This method orchestrates the entire test execution flow:
        1. Load test case from database
        2. Execute multiple runs in parallel
        3. Evaluate responses (if configured)
        4. Calculate aggregate metrics
        5. Store results in database

        Args:
            test_case_id: ID of the test case to run
            override_runs: Optional override for number of runs
            override_params: Optional override for model parameters

        Returns:
            TestResult: Stored test result with all run details

        Raises:
            ValueError: If test case not found
            Exception: If test execution fails
        """
        # Load test case
        test_case = self.db.query(TestCase).filter(TestCase.id == test_case_id).first()
        if not test_case:
            raise ValueError(f"Test case with id {test_case_id} not found")

        # Determine number of runs
        num_runs = override_runs if override_runs is not None else test_case.runs

        # Create test result record
        test_result = TestResult(
            test_case_id=test_case_id,
            status=TestStatus.RUNNING,
            execution_date=datetime.utcnow(),
            total_runs=num_runs,
            successful_runs=0,
            failed_runs=0
        )
        self.db.add(test_result)
        self.db.commit()
        self.db.refresh(test_result)

        try:
            # Execute all runs in parallel
            run_responses = await self._execute_runs(
                test_case=test_case,
                test_result_id=test_result.id,
                num_runs=num_runs,
                override_params=override_params
            )

            # Store run responses in database
            for run_response in run_responses:
                self.db.add(run_response)
            self.db.commit()

            # Calculate aggregate metrics
            self._calculate_aggregates(test_result, run_responses)

            # Evaluate responses if configured
            if test_case.evaluation_type != EvaluationType.NONE:
                await self._evaluate_responses(test_case, test_result, run_responses)

            # Calculate consistency metrics
            self._calculate_consistency_metrics(test_result, run_responses)

            # Update test result status
            test_result.status = TestStatus.COMPLETED
            test_result.completed_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(test_result)

            return test_result

        except Exception as e:
            # Update test result with error information
            test_result.status = TestStatus.FAILED
            test_result.error_message = str(e)
            test_result.completed_at = datetime.utcnow()
            self.db.commit()
            raise

    async def _execute_runs(
        self,
        test_case: TestCase,
        test_result_id: int,
        num_runs: int,
        override_params: Optional[Dict[str, Any]] = None
    ) -> List[TestRunResponse]:
        """
        Execute multiple test runs in parallel.

        Args:
            test_case: Test case to execute
            test_result_id: ID of the test result
            num_runs: Number of runs to execute
            override_params: Optional parameter overrides

        Returns:
            List of TestRunResponse objects with results
        """
        # Prepare messages once (same for all runs)
        messages = prepare_messages_from_test_case(
            system_prompt=test_case.system_prompt,
            global_prompt=test_case.global_prompt,
            conversation_history=test_case.conversation_history,
            prompt=test_case.prompt
        )

        # Merge override params with test case params
        params = {}
        if test_case.additional_params:
            params.update(test_case.additional_params)
        if override_params:
            params.update(override_params)

        # Create tasks for all runs
        tasks = [
            self._execute_single_run(
                run_number=i + 1,
                test_result_id=test_result_id,
                test_case=test_case,
                messages=messages,
                additional_params=params
            )
            for i in range(num_runs)
        ]

        # Execute all runs in parallel
        run_responses = await asyncio.gather(*tasks, return_exceptions=True)

        # Convert exceptions to failed run responses
        processed_responses = []
        for i, response in enumerate(run_responses):
            if isinstance(response, Exception):
                processed_responses.append(
                    self._create_failed_run_response(
                        run_number=i + 1,
                        test_result_id=test_result_id,
                        test_case=test_case,
                        error=response
                    )
                )
            else:
                processed_responses.append(response)

        return processed_responses

    async def _execute_single_run(
        self,
        run_number: int,
        test_result_id: int,
        test_case: TestCase,
        messages: List[Dict[str, str]],
        additional_params: Dict[str, Any]
    ) -> TestRunResponse:
        """
        Execute a single test run.

        Args:
            run_number: Run number (1-indexed)
            test_result_id: ID of the test result
            test_case: Test case configuration
            messages: Prepared message list
            additional_params: Additional parameters

        Returns:
            TestRunResponse with run results
        """
        try:
            # Send LLM request
            response = await send_llm_request(
                provider=test_case.provider,
                model=test_case.model,
                messages=messages,
                temperature=test_case.temperature,
                max_tokens=test_case.max_tokens,
                top_p=test_case.top_p,
                **additional_params
            )

            # Calculate cost
            cost = calculate_cost(
                prompt_tokens=response.get("prompt_tokens", 0),
                completion_tokens=response.get("completion_tokens", 0),
                model=test_case.model
            )

            # Create run response
            run_response = TestRunResponse(
                test_result_id=test_result_id,
                run_number=run_number,
                timestamp=datetime.utcnow(),
                success=True,
                response_text=response.get("response_text", ""),
                raw_response=response.get("raw_response"),
                latency=response.get("latency"),
                prompt_tokens=response.get("prompt_tokens"),
                completion_tokens=response.get("completion_tokens"),
                total_tokens=response.get("total_tokens"),
                cost=cost,
                model_used=response.get("model_used", test_case.model),
                provider_used=test_case.provider
            )

            return run_response

        except Exception as e:
            return self._create_failed_run_response(
                run_number=run_number,
                test_result_id=test_result_id,
                test_case=test_case,
                error=e
            )

    def _create_failed_run_response(
        self,
        run_number: int,
        test_result_id: int,
        test_case: TestCase,
        error: Exception
    ) -> TestRunResponse:
        """
        Create a TestRunResponse for a failed run.

        Args:
            run_number: Run number
            test_result_id: ID of the test result
            test_case: Test case configuration
            error: Exception that occurred

        Returns:
            TestRunResponse with error information
        """
        return TestRunResponse(
            test_result_id=test_result_id,
            run_number=run_number,
            timestamp=datetime.utcnow(),
            success=False,
            error_message=str(error),
            error_type=type(error).__name__,
            model_used=test_case.model,
            provider_used=test_case.provider
        )

    def _calculate_aggregates(
        self,
        test_result: TestResult,
        run_responses: List[TestRunResponse]
    ) -> None:
        """
        Calculate aggregate metrics from run responses.

        Args:
            test_result: Test result to update
            run_responses: List of run responses
        """
        successful_runs = [r for r in run_responses if r.success]
        failed_runs = [r for r in run_responses if not r.success]

        # Count successful and failed runs
        test_result.successful_runs = len(successful_runs)
        test_result.failed_runs = len(failed_runs)

        if not successful_runs:
            return

        # Latency aggregates
        latencies = [r.latency for r in successful_runs if r.latency is not None]
        if latencies:
            test_result.avg_latency = sum(latencies) / len(latencies)
            test_result.min_latency = min(latencies)
            test_result.max_latency = max(latencies)
            test_result.total_latency = sum(latencies)

        # Token usage aggregates
        prompt_tokens = [r.prompt_tokens for r in successful_runs if r.prompt_tokens is not None]
        completion_tokens = [r.completion_tokens for r in successful_runs if r.completion_tokens is not None]
        total_tokens = [r.total_tokens for r in successful_runs if r.total_tokens is not None]

        if prompt_tokens:
            test_result.avg_prompt_tokens = sum(prompt_tokens) / len(prompt_tokens)
            test_result.total_prompt_tokens = sum(prompt_tokens)

        if completion_tokens:
            test_result.avg_completion_tokens = sum(completion_tokens) / len(completion_tokens)
            test_result.total_completion_tokens = sum(completion_tokens)

        if total_tokens:
            test_result.avg_total_tokens = sum(total_tokens) / len(total_tokens)
            test_result.total_tokens = sum(total_tokens)

        # Cost aggregates
        costs = [r.cost for r in successful_runs if r.cost is not None]
        if costs:
            test_result.avg_cost = sum(costs) / len(costs)
            test_result.total_cost = sum(costs)

    async def _evaluate_responses(
        self,
        test_case: TestCase,
        test_result: TestResult,
        run_responses: List[TestRunResponse]
    ) -> None:
        """
        Evaluate all responses using the configured evaluation method.

        Args:
            test_case: Test case with evaluation configuration
            test_result: Test result to update with evaluation metrics
            run_responses: List of run responses to evaluate
        """
        successful_runs = [r for r in run_responses if r.success and r.response_text]

        if not successful_runs:
            return

        # Evaluate each response
        evaluation_results = await self.evaluation_service.evaluate_batch(
            responses=[r.response_text for r in successful_runs],
            prompt=test_case.prompt,
            evaluation_type=test_case.evaluation_type.value,
            evaluation_model_provider=test_case.evaluation_model_provider,
            evaluation_model=test_case.evaluation_model,
            expected_output=test_case.expected_output,
            criteria=test_case.evaluation_criteria,
            preset=test_case.evaluation_preset
        )

        # Update run responses with evaluation results
        for run_response, eval_result in zip(successful_runs, evaluation_results):
            run_response.evaluation_score = eval_result.get("score")
            run_response.evaluation_details = eval_result.get("details")
            run_response.evaluation_feedback = eval_result.get("feedback")

        # Calculate evaluation aggregates
        scores = [r.evaluation_score for r in successful_runs if r.evaluation_score is not None]
        if scores:
            test_result.avg_evaluation_score = sum(scores) / len(scores)
            test_result.min_evaluation_score = min(scores)
            test_result.max_evaluation_score = max(scores)

            # Store evaluation breakdown
            test_result.evaluation_breakdown = {
                "scores": scores,
                "count": len(scores),
                "distribution": self._calculate_score_distribution(scores)
            }

    def _calculate_consistency_metrics(
        self,
        test_result: TestResult,
        run_responses: List[TestRunResponse]
    ) -> None:
        """
        Calculate consistency and diversity metrics.

        Args:
            test_result: Test result to update
            run_responses: List of run responses
        """
        successful_runs = [r for r in run_responses if r.success and r.response_text]

        if len(successful_runs) < 2:
            return

        responses = [r.response_text for r in successful_runs]

        # Calculate consistency score (how similar responses are)
        test_result.consistency_score = calculate_consistency_score(responses, method="cosine")

        # Calculate diversity score (how different responses are)
        test_result.response_diversity = calculate_diversity_score(responses, method="cosine")

    def _calculate_score_distribution(self, scores: List[float]) -> Dict[str, int]:
        """
        Calculate distribution of evaluation scores.

        Args:
            scores: List of evaluation scores (0-10 scale)

        Returns:
            Dictionary with score ranges and counts
        """
        distribution = {
            "0-2": 0,
            "2-4": 0,
            "4-6": 0,
            "6-8": 0,
            "8-10": 0
        }

        for score in scores:
            if score < 2:
                distribution["0-2"] += 1
            elif score < 4:
                distribution["2-4"] += 1
            elif score < 6:
                distribution["4-6"] += 1
            elif score < 8:
                distribution["6-8"] += 1
            else:
                distribution["8-10"] += 1

        return distribution

    async def cancel_test(self, test_result_id: int) -> bool:
        """
        Cancel a running test.

        Args:
            test_result_id: ID of the test result to cancel

        Returns:
            True if test was cancelled, False if test was not running

        Note:
            This is a best-effort cancellation. Already-running requests
            will complete, but no new runs will be started.
        """
        test_result = self.db.query(TestResult).filter(TestResult.id == test_result_id).first()

        if not test_result:
            raise ValueError(f"Test result with id {test_result_id} not found")

        if test_result.status != TestStatus.RUNNING:
            return False

        test_result.status = TestStatus.CANCELLED
        test_result.completed_at = datetime.utcnow()
        self.db.commit()

        return True

    def get_test_result(self, test_result_id: int, include_runs: bool = True) -> Optional[TestResult]:
        """
        Get test result by ID.

        Args:
            test_result_id: ID of the test result
            include_runs: Whether to include individual run responses

        Returns:
            TestResult or None if not found
        """
        test_result = self.db.query(TestResult).filter(TestResult.id == test_result_id).first()

        if test_result and include_runs:
            # Force load run_responses relationship
            _ = test_result.run_responses

        return test_result
