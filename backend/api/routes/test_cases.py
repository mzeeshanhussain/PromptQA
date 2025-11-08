"""
Test Case CRUD Routes

This module provides API endpoints for test case management including
create, read, update, delete, list, duplicate, and statistics operations.
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException
from fastapi import status as http_status, Query
from sqlalchemy.orm import Session

from api.dependencies import get_database, get_test_case_service
from models.pydantic_models import (
    TestCaseCreate,
    TestCaseUpdate,
    TestCaseResponse,
    TestCaseListResponse
)
from services.test_case_service import TestCaseService


router = APIRouter(prefix="/api/test-cases", tags=["Test Cases"])


@router.get("", response_model=TestCaseListResponse)
def list_test_cases(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=500, description="Maximum records to return"),
    provider: Optional[str] = Query(None, description="Filter by provider"),
    model: Optional[str] = Query(None, description="Filter by model"),
    tags: Optional[str] = Query(None, description="Filter by tags (comma-separated)"),
    search: Optional[str] = Query(None, description="Search in name, description, prompt"),
    evaluation_type: Optional[str] = Query(None, description="Filter by evaluation type"),
    sort_by: str = Query("created_at", description="Field to sort by"),
    sort_order: str = Query("desc", description="Sort order (asc, desc)"),
    service: TestCaseService = Depends(get_test_case_service)
):
    """
    List test cases with filtering, pagination, and sorting.

    Supports comprehensive filtering by provider, model, tags, evaluation type,
    and text search. Results are paginated and can be sorted by various fields.

    Query Parameters:
        - skip: Number of records to skip (for pagination)
        - limit: Maximum number of records to return
        - provider: Filter by LLM provider
        - model: Filter by model name
        - tags: Comma-separated list of tags to filter by
        - search: Text search across name, description, and prompt
        - evaluation_type: Filter by evaluation type (criteria, expected_output, none)
        - sort_by: Field to sort by (created_at, updated_at, name)
        - sort_order: Sort direction (asc, desc)

    Returns:
        Object containing:
        - total: Total number of test cases matching filters
        - test_cases: List of test case objects

    Example:
        GET /api/test-cases?provider=openai&limit=20&search=translation
    """
    # Parse tags if provided
    tags_list = [t.strip() for t in tags.split(",")] if tags else None

    # Get test cases
    test_cases, total = service.list_test_cases(
        skip=skip,
        limit=limit,
        provider=provider,
        model=model,
        tags=tags_list,
        search=search,
        evaluation_type=evaluation_type,
        sort_by=sort_by,
        sort_order=sort_order
    )

    # Convert to response models
    test_case_responses = [
        TestCaseResponse.model_validate(tc) for tc in test_cases
    ]

    return TestCaseListResponse(
        total=total,
        test_cases=test_case_responses
    )


@router.get("/{test_case_id}", response_model=TestCaseResponse)
def get_test_case(
    test_case_id: int,
    service: TestCaseService = Depends(get_test_case_service)
):
    """
    Get a specific test case by ID.

    Retrieves complete details for a single test case including all
    configuration, prompts, and evaluation settings.

    Args:
        test_case_id: ID of the test case

    Returns:
        Complete test case object

    Raises:
        HTTPException 404: If test case not found

    Example:
        GET /api/test-cases/123
    """
    test_case = service.get_test_case(test_case_id)

    if not test_case:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail=f"Test case with id {test_case_id} not found"
        )

    return TestCaseResponse.model_validate(test_case)


@router.post("", response_model=TestCaseResponse, status_code=http_status.HTTP_201_CREATED)
def create_test_case(
    test_case: TestCaseCreate,
    service: TestCaseService = Depends(get_test_case_service)
):
    """
    Create a new test case.

    Creates a new test case with the provided configuration including
    prompt, model settings, and evaluation configuration.

    Request Body:
        TestCaseCreate object with all required fields

    Returns:
        Created test case object with assigned ID

    Raises:
        HTTPException 400: If validation fails
        HTTPException 500: If creation fails

    Example:
        POST /api/test-cases
        {
            "name": "Translation Test",
            "prompt": "Translate 'Hello' to Spanish",
            "provider": "openai",
            "model": "gpt-4",
            "runs": 3
        }
    """
    try:
        created_test_case = service.create_test_case(test_case)
        return TestCaseResponse.model_validate(created_test_case)
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create test case: {str(e)}"
        )


@router.put("/{test_case_id}", response_model=TestCaseResponse)
def update_test_case(
    test_case_id: int,
    test_case_update: TestCaseUpdate,
    service: TestCaseService = Depends(get_test_case_service)
):
    """
    Update an existing test case.

    Updates the specified test case with new values. Only provided
    fields will be updated; omitted fields remain unchanged.

    Args:
        test_case_id: ID of the test case to update

    Request Body:
        TestCaseUpdate object with fields to update

    Returns:
        Updated test case object

    Raises:
        HTTPException 404: If test case not found
        HTTPException 500: If update fails

    Example:
        PUT /api/test-cases/123
        {
            "name": "Updated Translation Test",
            "runs": 5
        }
    """
    try:
        updated_test_case = service.update_test_case(test_case_id, test_case_update)

        if not updated_test_case:
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail=f"Test case with id {test_case_id} not found"
            )

        return TestCaseResponse.model_validate(updated_test_case)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update test case: {str(e)}"
        )


@router.delete("/{test_case_id}", status_code=http_status.HTTP_204_NO_CONTENT)
def delete_test_case(
    test_case_id: int,
    service: TestCaseService = Depends(get_test_case_service)
):
    """
    Delete a test case.

    Permanently deletes the specified test case and all associated
    test results and run responses (cascade delete).

    Args:
        test_case_id: ID of the test case to delete

    Returns:
        204 No Content on success

    Raises:
        HTTPException 404: If test case not found
        HTTPException 500: If deletion fails

    Example:
        DELETE /api/test-cases/123
    """
    try:
        deleted = service.delete_test_case(test_case_id)

        if not deleted:
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail=f"Test case with id {test_case_id} not found"
            )

        return None
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete test case: {str(e)}"
        )


@router.post("/{test_case_id}/duplicate", response_model=TestCaseResponse, status_code=http_status.HTTP_201_CREATED)
def duplicate_test_case(
    test_case_id: int,
    new_name: Optional[str] = Query(None, description="Name for duplicated test case"),
    service: TestCaseService = Depends(get_test_case_service)
):
    """
    Duplicate an existing test case.

    Creates a copy of the specified test case with all configuration.
    Test results and run history are not copied.

    Args:
        test_case_id: ID of the test case to duplicate
        new_name: Optional custom name for the duplicate (defaults to "Copy of {original_name}")

    Returns:
        Duplicated test case object with new ID

    Raises:
        HTTPException 404: If original test case not found
        HTTPException 500: If duplication fails

    Example:
        POST /api/test-cases/123/duplicate?new_name=Translation Test v2
    """
    try:
        duplicated = service.duplicate_test_case(test_case_id, new_name)

        if not duplicated:
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail=f"Test case with id {test_case_id} not found"
            )

        return TestCaseResponse.model_validate(duplicated)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to duplicate test case: {str(e)}"
        )


@router.get("/statistics/summary")
def get_test_case_statistics(
    service: TestCaseService = Depends(get_test_case_service)
):
    """
    Get aggregate statistics about test cases.

    Returns summary statistics including total count, breakdown by
    provider, evaluation type, and test type.

    Returns:
        Dictionary containing:
        - total_count: Total number of test cases
        - by_provider: Count by provider (openai, anthropic, etc.)
        - by_evaluation_type: Count by evaluation type
        - by_type: Count by test type

    Example:
        GET /api/test-cases/statistics/summary

        Response:
        {
            "total_count": 45,
            "by_provider": {
                "openai": 25,
                "anthropic": 15,
                "google": 5
            },
            "by_evaluation_type": {
                "criteria": 20,
                "expected_output": 15,
                "none": 10
            },
            "by_type": {
                "single": 40,
                "comparison": 5
            }
        }
    """
    try:
        stats = service.get_statistics()
        return stats
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get statistics: {str(e)}"
        )


@router.post("/bulk-delete", status_code=http_status.HTTP_200_OK)
def bulk_delete_test_cases(
    test_case_ids: List[int],
    service: TestCaseService = Depends(get_test_case_service)
):
    """
    Delete multiple test cases at once.

    Permanently deletes all specified test cases and their associated
    results (cascade delete).

    Request Body:
        List of test case IDs to delete

    Returns:
        Object with deletion count

    Example:
        POST /api/test-cases/bulk-delete
        [123, 124, 125]

        Response:
        {
            "deleted_count": 3,
            "message": "Successfully deleted 3 test cases"
        }
    """
    try:
        deleted_count = service.bulk_delete_test_cases(test_case_ids)

        return {
            "deleted_count": deleted_count,
            "message": f"Successfully deleted {deleted_count} test case(s)"
        }
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete test cases: {str(e)}"
        )


@router.get("/search/{query}")
def search_test_cases(
    query: str,
    limit: int = Query(20, ge=1, le=100),
    service: TestCaseService = Depends(get_test_case_service)
):
    """
    Full-text search across test cases.

    Searches in test case name, description, prompt, and system prompt fields.

    Args:
        query: Search query string
        limit: Maximum number of results to return

    Returns:
        List of matching test cases

    Example:
        GET /api/test-cases/search/translation?limit=10
    """
    try:
        test_cases = service.search_test_cases(query, limit)
        return [TestCaseResponse.model_validate(tc) for tc in test_cases]
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}"
        )
