"""
Results and History Routes

This module provides API endpoints for managing test results including
listing, retrieval, deletion, export, statistics, and comparison.
"""

from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from fastapi import status as http_status, Query, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
import io

from api.dependencies import get_database, get_result_service
from services.result_service import ResultService
from models.pydantic_models import (
    ResultResponse,
    ResultListResponse
)


router = APIRouter(prefix="/api/results", tags=["Results"])


# Additional response models
class StatisticsResponse(BaseModel):
    """Response model for aggregate statistics."""
    total_results: int
    completed_results: int
    failed_results: int
    running_results: int
    avg_latency: Optional[float] = None
    avg_cost: Optional[float] = None
    avg_evaluation_score: Optional[float] = None
    total_cost: float
    total_tokens: int
    total_runs: int
    successful_runs: int
    success_rate: float


class CompareResultsRequest(BaseModel):
    """Request model for comparing results."""
    result_ids: List[int] = Field(..., min_items=2, max_items=10, description="List of result IDs to compare")


@router.get("", response_model=ResultListResponse)
def list_results(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=500, description="Maximum records to return"),
    test_case_id: Optional[int] = Query(None, description="Filter by test case ID"),
    status: Optional[str] = Query(None, description="Filter by status"),
    provider: Optional[str] = Query(None, description="Filter by provider"),
    model: Optional[str] = Query(None, description="Filter by model"),
    min_date: Optional[datetime] = Query(None, description="Minimum execution date"),
    max_date: Optional[datetime] = Query(None, description="Maximum execution date"),
    min_score: Optional[float] = Query(None, ge=0, le=10, description="Minimum evaluation score"),
    max_score: Optional[float] = Query(None, ge=0, le=10, description="Maximum evaluation score"),
    sort_by: str = Query("execution_date", description="Field to sort by"),
    sort_order: str = Query("desc", description="Sort order (asc, desc)"),
    service: ResultService = Depends(get_result_service)
):
    """
    List test results with filtering, pagination, and sorting.

    Supports comprehensive filtering by test case, status, provider, model,
    date range, and evaluation scores. Results are paginated and sortable.

    Query Parameters:
        - skip: Number of records to skip (for pagination)
        - limit: Maximum number of records to return
        - test_case_id: Filter by specific test case
        - status: Filter by execution status (pending, running, completed, failed, cancelled)
        - provider: Filter by LLM provider
        - model: Filter by model name
        - min_date: Filter results after this date
        - max_date: Filter results before this date
        - min_score: Minimum evaluation score (0-10)
        - max_score: Maximum evaluation score (0-10)
        - sort_by: Field to sort by (execution_date, avg_latency, avg_cost, etc.)
        - sort_order: Sort direction (asc, desc)

    Returns:
        Object containing:
        - total: Total number of results matching filters
        - results: List of result objects

    Example:
        GET /api/results?test_case_id=123&status=completed&limit=20
    """
    try:
        results, total = service.list_results(
            skip=skip,
            limit=limit,
            test_case_id=test_case_id,
            status=status,
            provider=provider,
            model=model,
            min_date=min_date,
            max_date=max_date,
            min_score=min_score,
            max_score=max_score,
            sort_by=sort_by,
            sort_order=sort_order
        )

        # Convert to response models
        result_responses = [
            ResultResponse.model_validate(r) for r in results
        ]

        return ResultListResponse(
            total=total,
            results=result_responses
        )

    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list results: {str(e)}"
        )


@router.get("/{result_id}", response_model=ResultResponse)
def get_result(
    result_id: int,
    include_runs: bool = Query(True, description="Include individual run responses"),
    service: ResultService = Depends(get_result_service)
):
    """
    Get a specific test result by ID.

    Retrieves complete details for a single test result including all
    aggregate metrics and optionally individual run responses.

    Args:
        result_id: ID of the test result
        include_runs: Whether to include individual run responses

    Returns:
        Complete test result object with all metrics

    Raises:
        HTTPException 404: If result not found

    Example:
        GET /api/results/789?include_runs=true
    """
    result = service.get_result(result_id, include_runs=include_runs)

    if not result:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=f"Result with id {result_id} not found"
        )

    return ResultResponse.model_validate(result)


@router.delete("/{result_id}", status_code=http_status.HTTP_204_NO_CONTENT)
def delete_result(
    result_id: int,
    service: ResultService = Depends(get_result_service)
):
    """
    Delete a test result.

    Permanently deletes the specified test result and all associated
    run responses (cascade delete).

    Args:
        result_id: ID of the result to delete

    Returns:
        204 No Content on success

    Raises:
        HTTPException 404: If result not found
        HTTPException 500: If deletion fails

    Example:
        DELETE /api/results/789
    """
    try:
        deleted = service.delete_result(result_id)

        if not deleted:
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail=f"Result with id {result_id} not found"
            )

        return None

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete result: {str(e)}"
        )


@router.post("/{result_id}/export")
def export_result(
    result_id: int,
    format: str = Query("json", regex="^(json|csv)$", description="Export format (json or csv)"),
    service: ResultService = Depends(get_result_service)
):
    """
    Export a test result to JSON or CSV format.

    Exports all result data including aggregate metrics and individual
    run responses in the specified format.

    Args:
        result_id: ID of the result to export
        format: Export format (json or csv)

    Returns:
        File download with exported data

    Raises:
        HTTPException 404: If result not found
        HTTPException 400: If format is invalid

    Example:
        POST /api/results/789/export?format=csv

        Returns CSV file download with all result data
    """
    try:
        exported_data = service.export_result(result_id, format=format)

        # Determine content type and filename
        if format == "json":
            media_type = "application/json"
            filename = f"result_{result_id}.json"
        else:  # csv
            media_type = "text/csv"
            filename = f"result_{result_id}.csv"

        # Create streaming response
        return StreamingResponse(
            io.StringIO(exported_data),
            media_type=media_type,
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )

    except ValueError as e:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Export failed: {str(e)}"
        )


@router.get("/statistics/summary", response_model=StatisticsResponse)
def get_statistics(
    test_case_id: Optional[int] = Query(None, description="Filter by test case ID"),
    days: Optional[int] = Query(None, ge=1, description="Filter for last N days"),
    service: ResultService = Depends(get_result_service)
):
    """
    Get aggregate statistics for results.

    Returns comprehensive statistics including counts, averages, totals,
    and success rates. Can be filtered by test case or date range.

    Query Parameters:
        - test_case_id: Optional filter by specific test case
        - days: Optional filter for last N days

    Returns:
        Statistics object with all aggregate metrics

    Example:
        GET /api/results/statistics/summary?days=30

        Response:
        {
            "total_results": 150,
            "completed_results": 140,
            "failed_results": 5,
            "running_results": 5,
            "avg_latency": 1.23,
            "avg_cost": 0.0015,
            "avg_evaluation_score": 8.5,
            "total_cost": 0.21,
            "total_tokens": 150000,
            "total_runs": 450,
            "successful_runs": 445,
            "success_rate": 98.89
        }
    """
    try:
        stats = service.get_statistics(test_case_id=test_case_id, days=days)

        return StatisticsResponse(
            total_results=stats["total_results"],
            completed_results=stats["completed_results"],
            failed_results=stats["failed_results"],
            running_results=stats["running_results"],
            avg_latency=stats["avg_latency"],
            avg_cost=stats["avg_cost"],
            avg_evaluation_score=stats["avg_evaluation_score"],
            total_cost=stats["total_cost"],
            total_tokens=stats["total_tokens"],
            total_runs=stats["total_runs"],
            successful_runs=stats["successful_runs"],
            success_rate=stats["success_rate"]
        )

    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get statistics: {str(e)}"
        )


@router.post("/compare")
def compare_results(
    request: CompareResultsRequest,
    service: ResultService = Depends(get_result_service)
):
    """
    Compare multiple test results.

    Provides side-by-side comparison of multiple test results with
    all key metrics for analysis.

    Request Body:
        Object containing:
        - result_ids: List of 2-10 result IDs to compare

    Returns:
        Comparison object with all results and their metrics

    Example:
        POST /api/results/compare
        {
            "result_ids": [789, 790, 791]
        }

        Response:
        {
            "result_count": 3,
            "results": [
                {
                    "id": 789,
                    "test_case_id": 123,
                    "execution_date": "2024-01-15T10:30:00",
                    "avg_latency": 1.23,
                    "avg_cost": 0.0015,
                    "avg_evaluation_score": 8.5
                },
                ...
            ]
        }
    """
    try:
        comparison = service.compare_results(request.result_ids)

        if "error" in comparison:
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail=comparison["error"]
            )

        return comparison

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Comparison failed: {str(e)}"
        )


@router.get("/test-case/{test_case_id}/summary")
def get_test_case_summary(
    test_case_id: int,
    service: ResultService = Depends(get_result_service)
):
    """
    Get summary statistics for a specific test case.

    Returns aggregated metrics across all executions of a test case
    including averages, mins, maxs, and last execution details.

    Args:
        test_case_id: ID of the test case

    Returns:
        Summary object with test case execution statistics

    Example:
        GET /api/results/test-case/123/summary

        Response:
        {
            "test_case_id": 123,
            "total_executions": 25,
            "avg_latency": {
                "mean": 1.23,
                "min": 0.98,
                "max": 1.56
            },
            "avg_cost": {
                "mean": 0.0015,
                "min": 0.0012,
                "max": 0.0018
            },
            "avg_score": {
                "mean": 8.5,
                "min": 7.8,
                "max": 9.2
            },
            "last_execution": {
                "date": "2024-01-15T10:30:00",
                "status": "completed",
                "avg_latency": 1.23,
                "avg_score": 8.5
            }
        }
    """
    try:
        summary = service.get_test_case_summary(test_case_id)
        return summary

    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get summary: {str(e)}"
        )


@router.delete("/cleanup", status_code=http_status.HTTP_200_OK)
def cleanup_old_results(
    days: int = Query(90, ge=1, le=365, description="Delete results older than N days"),
    service: ResultService = Depends(get_result_service)
):
    """
    Delete old test results.

    Permanently deletes test results older than the specified number of days.
    Use with caution - this operation cannot be undone.

    Query Parameters:
        - days: Delete results older than this many days (default: 90)

    Returns:
        Object with deletion count

    Example:
        DELETE /api/results/cleanup?days=90

        Response:
        {
            "deleted_count": 15,
            "message": "Successfully deleted 15 results older than 90 days"
        }
    """
    try:
        deleted_count = service.cleanup_old_results(days=days)

        return {
            "deleted_count": deleted_count,
            "message": f"Successfully deleted {deleted_count} result(s) older than {days} days"
        }

    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Cleanup failed: {str(e)}"
        )


@router.get("/latest/{test_case_id}", response_model=ResultResponse)
def get_latest_result(
    test_case_id: int,
    service: ResultService = Depends(get_result_service)
):
    """
    Get the most recent result for a test case.

    Retrieves the latest execution result for the specified test case,
    useful for displaying current status.

    Args:
        test_case_id: ID of the test case

    Returns:
        Latest test result object

    Raises:
        HTTPException 404: If no results found for test case

    Example:
        GET /api/results/latest/123
    """
    result = service.get_latest_result(test_case_id)

    if not result:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=f"No results found for test case {test_case_id}"
        )

    return ResultResponse.model_validate(result)
