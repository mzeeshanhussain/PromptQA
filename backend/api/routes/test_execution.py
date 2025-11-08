"""
Test Execution Routes

This module provides API endpoints for executing tests including
ad-hoc tests, saved test cases, status checking, and cancellation.
"""

from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from fastapi import status as http_status, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from api.dependencies import get_database, get_test_runner, get_test_case_service
from services.test_runner import TestRunner
from services.test_case_service import TestCaseService
from models.pydantic_models import (
    TestRunRequest,
    TestRunResponse,
    ResultResponse,
    TestCaseCreate
)
from models.database_models import TestStatus


router = APIRouter(prefix="/api/tests", tags=["Test Execution"])


# Additional request/response models
class AdHocTestRequest(BaseModel):
    """Request model for running an ad-hoc test without saving."""
    test_case: TestCaseCreate = Field(..., description="Test case configuration")
    save_test_case: bool = Field(default=False, description="Whether to save the test case")

    class Config:
        extra = "forbid"


class TestStatusResponse(BaseModel):
    """Response model for test status."""
    test_id: int
    status: str
    progress: Optional[Dict[str, Any]] = None
    message: Optional[str] = None
    result: Optional[ResultResponse] = None


class CancelTestResponse(BaseModel):
    """Response model for test cancellation."""
    success: bool
    message: str
    test_id: int


@router.post("/run", response_model=TestRunResponse)
async def run_ad_hoc_test(
    request: AdHocTestRequest,
    background_tasks: BackgroundTasks,
    runner: TestRunner = Depends(get_test_runner),
    test_case_service: TestCaseService = Depends(get_test_case_service)
):
    """
    Run an ad-hoc test without saving the test case.

    Executes a test with the provided configuration. Optionally saves
    the test case for future use.

    Request Body:
        - test_case: Complete test case configuration
        - save_test_case: Whether to save the test case (default: false)

    Returns:
        Test execution result with status and metrics

    Example:
        POST /api/tests/run
        {
            "test_case": {
                "name": "Quick Translation Test",
                "prompt": "Translate 'Hello' to Spanish",
                "provider": "openai",
                "model": "gpt-4",
                "runs": 3
            },
            "save_test_case": false
        }

        Response:
        {
            "result_id": 456,
            "status": "completed",
            "message": "Test completed successfully",
            "result": {
                "id": 456,
                "total_runs": 3,
                "successful_runs": 3,
                "avg_latency": 1.23,
                "avg_cost": 0.0012
            }
        }
    """
    try:
        # Save test case if requested
        test_case = None
        if request.save_test_case:
            test_case = test_case_service.create_test_case(request.test_case)
            test_case_id = test_case.id
        else:
            # Create temporary test case
            test_case = test_case_service.create_test_case(request.test_case)
            test_case_id = test_case.id

        # Run the test
        test_result = await runner.run_test(test_case_id)

        # Delete temporary test case if not saved
        if not request.save_test_case:
            test_case_service.delete_test_case(test_case_id)

        return TestRunResponse(
            result_id=test_result.id,
            status=test_result.status.value,
            message="Test completed successfully",
            result=ResultResponse.model_validate(test_result)
        )

    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Test execution failed: {str(e)}"
        )


@router.post("/run/{test_case_id}", response_model=TestRunResponse)
async def run_saved_test_case(
    test_case_id: int,
    override_runs: Optional[int] = None,
    override_params: Optional[Dict[str, Any]] = None,
    background_tasks: BackgroundTasks = None,
    runner: TestRunner = Depends(get_test_runner),
    test_case_service: TestCaseService = Depends(get_test_case_service)
):
    """
    Run a saved test case by ID.

    Executes a previously saved test case with optional parameter overrides.
    This is the primary endpoint for running tests in production.

    Args:
        test_case_id: ID of the test case to run
        override_runs: Optional override for number of runs
        override_params: Optional override for model parameters

    Returns:
        Test execution result with status and metrics

    Raises:
        HTTPException 404: If test case not found
        HTTPException 500: If execution fails

    Example:
        POST /api/tests/run/123?override_runs=5

        Response:
        {
            "result_id": 789,
            "status": "completed",
            "message": "Test completed successfully",
            "result": {
                "id": 789,
                "test_case_id": 123,
                "total_runs": 5,
                "successful_runs": 5,
                "failed_runs": 0,
                "avg_latency": 1.45,
                "avg_cost": 0.0015,
                "avg_evaluation_score": 8.5
            }
        }
    """
    # Verify test case exists
    test_case = test_case_service.get_test_case(test_case_id)
    if not test_case:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=f"Test case with id {test_case_id} not found"
        )

    try:
        # Run the test
        test_result = await runner.run_test(
            test_case_id=test_case_id,
            override_runs=override_runs,
            override_params=override_params
        )

        return TestRunResponse(
            result_id=test_result.id,
            status=test_result.status.value,
            message="Test completed successfully",
            result=ResultResponse.model_validate(test_result)
        )

    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Test execution failed: {str(e)}"
        )


@router.get("/{test_id}/status", response_model=TestStatusResponse)
def get_test_status(
    test_id: int,
    runner: TestRunner = Depends(get_test_runner)
):
    """
    Get the current status of a test execution.

    Retrieves the current execution status and progress information
    for a running or completed test. Useful for polling during async execution.

    Args:
        test_id: ID of the test result to check

    Returns:
        Test status object with current state and progress

    Raises:
        HTTPException 404: If test not found

    Example:
        GET /api/tests/789/status

        Response:
        {
            "test_id": 789,
            "status": "running",
            "progress": {
                "completed_runs": 3,
                "total_runs": 5,
                "percent_complete": 60
            },
            "message": "Test in progress",
            "result": null
        }
    """
    test_result = runner.get_test_result(test_id, include_runs=False)

    if not test_result:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=f"Test with id {test_id} not found"
        )

    # Calculate progress
    progress = None
    if test_result.status == TestStatus.RUNNING:
        completed_runs = test_result.successful_runs + test_result.failed_runs
        total_runs = test_result.total_runs
        percent_complete = (completed_runs / total_runs * 100) if total_runs > 0 else 0

        progress = {
            "completed_runs": completed_runs,
            "total_runs": total_runs,
            "percent_complete": round(percent_complete, 1)
        }

    # Determine message
    status_messages = {
        TestStatus.PENDING: "Test is pending execution",
        TestStatus.RUNNING: "Test is currently running",
        TestStatus.COMPLETED: "Test completed successfully",
        TestStatus.FAILED: f"Test failed: {test_result.error_message}",
        TestStatus.CANCELLED: "Test was cancelled"
    }
    message = status_messages.get(test_result.status, "Unknown status")

    # Include result if completed
    result = None
    if test_result.status in [TestStatus.COMPLETED, TestStatus.FAILED, TestStatus.CANCELLED]:
        result = ResultResponse.model_validate(test_result)

    return TestStatusResponse(
        test_id=test_id,
        status=test_result.status.value,
        progress=progress,
        message=message,
        result=result
    )


@router.post("/{test_id}/cancel", response_model=CancelTestResponse)
async def cancel_test(
    test_id: int,
    runner: TestRunner = Depends(get_test_runner)
):
    """
    Cancel a running test.

    Attempts to cancel a test that is currently executing. This is a
    best-effort operation - already-running requests will complete,
    but no new runs will be started.

    Args:
        test_id: ID of the test to cancel

    Returns:
        Cancellation status

    Raises:
        HTTPException 404: If test not found
        HTTPException 400: If test is not running

    Example:
        POST /api/tests/789/cancel

        Response:
        {
            "success": true,
            "message": "Test cancelled successfully",
            "test_id": 789
        }
    """
    try:
        cancelled = await runner.cancel_test(test_id)

        if cancelled:
            return CancelTestResponse(
                success=True,
                message="Test cancelled successfully",
                test_id=test_id
            )
        else:
            # Test was not running
            test_result = runner.get_test_result(test_id, include_runs=False)
            if not test_result:
                raise HTTPException(
                    status_code=http_status.HTTP_404_NOT_FOUND,
                    detail=f"Test with id {test_id} not found"
                )

            return CancelTestResponse(
                success=False,
                message=f"Test is not running (status: {test_result.status.value})",
                test_id=test_id
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cancel test: {str(e)}"
        )


@router.post("/batch-run", response_model=Dict[str, Any])
async def run_batch_tests(
    test_case_ids: list[int],
    override_runs: Optional[int] = None,
    background_tasks: BackgroundTasks = None,
    runner: TestRunner = Depends(get_test_runner),
    test_case_service: TestCaseService = Depends(get_test_case_service)
):
    """
    Run multiple test cases in batch.

    Executes multiple test cases sequentially. Returns immediately with
    test IDs if using background tasks, or waits for all to complete.

    Request Body:
        List of test case IDs to run

    Query Parameters:
        - override_runs: Optional override for number of runs (applies to all)

    Returns:
        Object with batch execution results

    Example:
        POST /api/tests/batch-run
        [123, 124, 125]

        Response:
        {
            "total_tests": 3,
            "started": 3,
            "failed": 0,
            "results": [
                {"test_case_id": 123, "result_id": 789, "status": "completed"},
                {"test_case_id": 124, "result_id": 790, "status": "completed"},
                {"test_case_id": 125, "result_id": 791, "status": "completed"}
            ]
        }
    """
    results = []
    failed = 0

    for test_case_id in test_case_ids:
        try:
            # Verify test case exists
            test_case = test_case_service.get_test_case(test_case_id)
            if not test_case:
                results.append({
                    "test_case_id": test_case_id,
                    "result_id": None,
                    "status": "failed",
                    "error": "Test case not found"
                })
                failed += 1
                continue

            # Run test
            test_result = await runner.run_test(
                test_case_id=test_case_id,
                override_runs=override_runs
            )

            results.append({
                "test_case_id": test_case_id,
                "result_id": test_result.id,
                "status": test_result.status.value
            })

        except Exception as e:
            results.append({
                "test_case_id": test_case_id,
                "result_id": None,
                "status": "failed",
                "error": str(e)
            })
            failed += 1

    return {
        "total_tests": len(test_case_ids),
        "started": len(test_case_ids) - failed,
        "failed": failed,
        "results": results
    }
