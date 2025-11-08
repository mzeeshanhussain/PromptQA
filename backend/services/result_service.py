"""
Result Service for Result Storage and Retrieval

This module provides the ResultService class for managing test results,
including retrieval, filtering, statistics, and export functionality.
"""

import csv
import json
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List, Literal
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_, or_

from models.database_models import (
    TestResult,
    TestRunResponse,
    TestCase,
    TestStatus
)


class ResultService:
    """
    Service for managing test results with retrieval, filtering, and export operations.

    This service provides comprehensive result management including querying,
    statistics calculation, and export to various formats.
    """

    def __init__(self, db: Session):
        """
        Initialize the result service.

        Args:
            db: Database session for operations
        """
        self.db = db

    def save_result(self, test_result: TestResult) -> TestResult:
        """
        Save or update a test result.

        Args:
            test_result: TestResult instance to save

        Returns:
            Saved TestResult with refreshed data

        Raises:
            Exception: If database operation fails
        """
        try:
            if test_result.id:
                # Update existing
                self.db.commit()
                self.db.refresh(test_result)
            else:
                # Create new
                self.db.add(test_result)
                self.db.commit()
                self.db.refresh(test_result)

            return test_result

        except Exception as e:
            self.db.rollback()
            raise Exception(f"Failed to save test result: {str(e)}")

    def get_result(self, result_id: int, include_runs: bool = True) -> Optional[TestResult]:
        """
        Get a test result by ID with optional run details.

        Args:
            result_id: ID of the test result
            include_runs: Whether to load individual run responses

        Returns:
            TestResult or None if not found
        """
        result = self.db.query(TestResult).filter(TestResult.id == result_id).first()

        if result and include_runs:
            # Force load relationships
            _ = result.run_responses
            _ = result.test_case

        return result

    def list_results(
        self,
        skip: int = 0,
        limit: int = 100,
        test_case_id: Optional[int] = None,
        status: Optional[str] = None,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        min_date: Optional[datetime] = None,
        max_date: Optional[datetime] = None,
        min_score: Optional[float] = None,
        max_score: Optional[float] = None,
        sort_by: str = "execution_date",
        sort_order: str = "desc"
    ) -> tuple[List[TestResult], int]:
        """
        List test results with filtering, pagination, and sorting.

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            test_case_id: Filter by test case ID
            status: Filter by status
            provider: Filter by provider (via test case)
            model: Filter by model (via test case)
            min_date: Minimum execution date
            max_date: Maximum execution date
            min_score: Minimum evaluation score
            max_score: Maximum evaluation score
            sort_by: Field to sort by
            sort_order: Sort order (asc, desc)

        Returns:
            Tuple of (results_list, total_count)
        """
        query = self.db.query(TestResult)

        # Join with test case if filtering by provider or model
        if provider or model:
            query = query.join(TestCase)

        # Apply filters
        if test_case_id:
            query = query.filter(TestResult.test_case_id == test_case_id)

        if status:
            query = query.filter(TestResult.status == TestStatus(status))

        if provider:
            query = query.filter(TestCase.provider == provider)

        if model:
            query = query.filter(TestCase.model == model)

        if min_date:
            query = query.filter(TestResult.execution_date >= min_date)

        if max_date:
            query = query.filter(TestResult.execution_date <= max_date)

        if min_score is not None:
            query = query.filter(TestResult.avg_evaluation_score >= min_score)

        if max_score is not None:
            query = query.filter(TestResult.avg_evaluation_score <= max_score)

        # Get total count before pagination
        total_count = query.count()

        # Apply sorting
        sort_column = getattr(TestResult, sort_by, TestResult.execution_date)
        if sort_order.lower() == "desc":
            query = query.order_by(desc(sort_column))
        else:
            query = query.order_by(sort_column)

        # Apply pagination
        results = query.offset(skip).limit(limit).all()

        return results, total_count

    def delete_result(self, result_id: int) -> bool:
        """
        Delete a test result.

        This will cascade delete all associated run responses.

        Args:
            result_id: ID of the result to delete

        Returns:
            True if deleted, False if not found

        Raises:
            Exception: If database operation fails
        """
        result = self.get_result(result_id, include_runs=False)
        if not result:
            return False

        try:
            self.db.delete(result)
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Failed to delete result: {str(e)}")

    def delete_results_by_test_case(self, test_case_id: int) -> int:
        """
        Delete all results for a test case.

        Args:
            test_case_id: ID of the test case

        Returns:
            Number of results deleted

        Raises:
            Exception: If database operation fails
        """
        try:
            deleted_count = self.db.query(TestResult).filter(
                TestResult.test_case_id == test_case_id
            ).delete(synchronize_session=False)

            self.db.commit()
            return deleted_count

        except Exception as e:
            self.db.rollback()
            raise Exception(f"Failed to delete results: {str(e)}")

    def get_statistics(
        self,
        test_case_id: Optional[int] = None,
        days: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Get statistics for dashboard and analytics.

        Args:
            test_case_id: Optional filter by test case
            days: Optional filter for last N days

        Returns:
            Dictionary with comprehensive statistics
        """
        query = self.db.query(TestResult)

        # Apply filters
        if test_case_id:
            query = query.filter(TestResult.test_case_id == test_case_id)

        if days:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            query = query.filter(TestResult.execution_date >= cutoff_date)

        # Total counts
        total_results = query.count()
        completed_results = query.filter(TestResult.status == TestStatus.COMPLETED).count()
        failed_results = query.filter(TestResult.status == TestStatus.FAILED).count()
        running_results = query.filter(TestResult.status == TestStatus.RUNNING).count()

        # Get completed results for metrics
        completed_query = query.filter(TestResult.status == TestStatus.COMPLETED)

        # Average metrics
        avg_latency = self.db.query(func.avg(TestResult.avg_latency)).filter(
            TestResult.status == TestStatus.COMPLETED
        ).scalar() or 0

        avg_cost = self.db.query(func.avg(TestResult.total_cost)).filter(
            TestResult.status == TestStatus.COMPLETED
        ).scalar() or 0

        avg_score = self.db.query(func.avg(TestResult.avg_evaluation_score)).filter(
            and_(
                TestResult.status == TestStatus.COMPLETED,
                TestResult.avg_evaluation_score.isnot(None)
            )
        ).scalar()

        # Total costs and tokens
        total_cost = self.db.query(func.sum(TestResult.total_cost)).filter(
            TestResult.status == TestStatus.COMPLETED
        ).scalar() or 0

        total_tokens = self.db.query(func.sum(TestResult.total_tokens)).filter(
            TestResult.status == TestStatus.COMPLETED
        ).scalar() or 0

        # Success rate
        total_runs = self.db.query(func.sum(TestResult.total_runs)).filter(
            TestResult.status == TestStatus.COMPLETED
        ).scalar() or 0

        successful_runs = self.db.query(func.sum(TestResult.successful_runs)).filter(
            TestResult.status == TestStatus.COMPLETED
        ).scalar() or 0

        success_rate = (successful_runs / total_runs * 100) if total_runs > 0 else 0

        # Recent results
        recent_results = query.order_by(desc(TestResult.execution_date)).limit(10).all()

        return {
            "total_results": total_results,
            "completed_results": completed_results,
            "failed_results": failed_results,
            "running_results": running_results,
            "avg_latency": round(avg_latency, 3) if avg_latency else None,
            "avg_cost": round(avg_cost, 6) if avg_cost else None,
            "avg_evaluation_score": round(avg_score, 2) if avg_score else None,
            "total_cost": round(total_cost, 6),
            "total_tokens": int(total_tokens),
            "total_runs": int(total_runs),
            "successful_runs": int(successful_runs),
            "success_rate": round(success_rate, 2),
            "recent_results": [
                {
                    "id": r.id,
                    "test_case_id": r.test_case_id,
                    "execution_date": r.execution_date.isoformat(),
                    "status": r.status.value,
                    "total_runs": r.total_runs,
                    "avg_latency": r.avg_latency,
                    "avg_evaluation_score": r.avg_evaluation_score
                }
                for r in recent_results
            ]
        }

    def get_test_case_summary(self, test_case_id: int) -> Dict[str, Any]:
        """
        Get summary statistics for a specific test case.

        Args:
            test_case_id: ID of the test case

        Returns:
            Dictionary with test case execution summary
        """
        results = self.db.query(TestResult).filter(
            TestResult.test_case_id == test_case_id,
            TestResult.status == TestStatus.COMPLETED
        ).all()

        if not results:
            return {
                "test_case_id": test_case_id,
                "total_executions": 0,
                "message": "No completed executions found"
            }

        # Calculate statistics
        total_executions = len(results)
        avg_latencies = [r.avg_latency for r in results if r.avg_latency]
        avg_costs = [r.total_cost for r in results if r.total_cost]
        avg_scores = [r.avg_evaluation_score for r in results if r.avg_evaluation_score]

        last_result = max(results, key=lambda r: r.execution_date)

        return {
            "test_case_id": test_case_id,
            "total_executions": total_executions,
            "avg_latency": {
                "mean": sum(avg_latencies) / len(avg_latencies) if avg_latencies else None,
                "min": min(avg_latencies) if avg_latencies else None,
                "max": max(avg_latencies) if avg_latencies else None
            },
            "avg_cost": {
                "mean": sum(avg_costs) / len(avg_costs) if avg_costs else None,
                "min": min(avg_costs) if avg_costs else None,
                "max": max(avg_costs) if avg_costs else None
            },
            "avg_score": {
                "mean": sum(avg_scores) / len(avg_scores) if avg_scores else None,
                "min": min(avg_scores) if avg_scores else None,
                "max": max(avg_scores) if avg_scores else None
            },
            "last_execution": {
                "date": last_result.execution_date.isoformat(),
                "status": last_result.status.value,
                "avg_latency": last_result.avg_latency,
                "avg_score": last_result.avg_evaluation_score
            }
        }

    def compare_results(self, result_ids: List[int]) -> Dict[str, Any]:
        """
        Compare multiple test results.

        Args:
            result_ids: List of result IDs to compare

        Returns:
            Dictionary with comparison data
        """
        results = self.db.query(TestResult).filter(
            TestResult.id.in_(result_ids)
        ).all()

        if not results:
            return {"error": "No results found"}

        comparison = {
            "result_count": len(results),
            "results": []
        }

        for result in results:
            comparison["results"].append({
                "id": result.id,
                "test_case_id": result.test_case_id,
                "execution_date": result.execution_date.isoformat(),
                "status": result.status.value,
                "total_runs": result.total_runs,
                "successful_runs": result.successful_runs,
                "avg_latency": result.avg_latency,
                "total_cost": result.total_cost,
                "avg_evaluation_score": result.avg_evaluation_score,
                "consistency_score": result.consistency_score
            })

        return comparison

    def export_result(
        self,
        result_id: int,
        format: Literal["json", "csv"] = "json"
    ) -> str:
        """
        Export a test result to JSON or CSV format.

        Args:
            result_id: ID of the result to export
            format: Export format (json or csv)

        Returns:
            Formatted string (JSON or CSV)

        Raises:
            ValueError: If result not found or format invalid
        """
        result = self.get_result(result_id, include_runs=True)
        if not result:
            raise ValueError(f"Result with id {result_id} not found")

        if format == "json":
            return self._export_json(result)
        elif format == "csv":
            return self._export_csv(result)
        else:
            raise ValueError(f"Invalid format: {format}. Must be 'json' or 'csv'")

    def _export_json(self, result: TestResult) -> str:
        """
        Export result as JSON.

        Args:
            result: TestResult to export

        Returns:
            JSON string
        """
        data = {
            "result_id": result.id,
            "test_case_id": result.test_case_id,
            "test_case_name": result.test_case.name if result.test_case else None,
            "status": result.status.value,
            "execution_date": result.execution_date.isoformat(),
            "completed_at": result.completed_at.isoformat() if result.completed_at else None,
            "total_runs": result.total_runs,
            "successful_runs": result.successful_runs,
            "failed_runs": result.failed_runs,
            "metrics": {
                "latency": {
                    "avg": result.avg_latency,
                    "min": result.min_latency,
                    "max": result.max_latency,
                    "total": result.total_latency
                },
                "tokens": {
                    "avg_prompt": result.avg_prompt_tokens,
                    "avg_completion": result.avg_completion_tokens,
                    "avg_total": result.avg_total_tokens,
                    "total_prompt": result.total_prompt_tokens,
                    "total_completion": result.total_completion_tokens,
                    "total": result.total_tokens
                },
                "cost": {
                    "avg": result.avg_cost,
                    "total": result.total_cost
                },
                "evaluation": {
                    "avg_score": result.avg_evaluation_score,
                    "min_score": result.min_evaluation_score,
                    "max_score": result.max_evaluation_score,
                    "breakdown": result.evaluation_breakdown
                },
                "consistency": {
                    "consistency_score": result.consistency_score,
                    "diversity_score": result.response_diversity
                }
            },
            "runs": [
                {
                    "run_number": run.run_number,
                    "success": run.success,
                    "response_text": run.response_text,
                    "latency": run.latency,
                    "prompt_tokens": run.prompt_tokens,
                    "completion_tokens": run.completion_tokens,
                    "total_tokens": run.total_tokens,
                    "cost": run.cost,
                    "evaluation_score": run.evaluation_score,
                    "evaluation_feedback": run.evaluation_feedback,
                    "error_message": run.error_message,
                    "timestamp": run.timestamp.isoformat()
                }
                for run in result.run_responses
            ]
        }

        return json.dumps(data, indent=2)

    def _export_csv(self, result: TestResult) -> str:
        """
        Export result as CSV.

        Args:
            result: TestResult to export

        Returns:
            CSV string
        """
        # CSV format includes one row per run
        import io

        output = io.StringIO()
        writer = csv.writer(output)

        # Write header
        writer.writerow([
            "result_id", "test_case_id", "test_case_name", "run_number",
            "success", "response_text", "latency", "prompt_tokens",
            "completion_tokens", "total_tokens", "cost", "evaluation_score",
            "evaluation_feedback", "error_message", "timestamp"
        ])

        # Write rows
        test_case_name = result.test_case.name if result.test_case else None

        for run in result.run_responses:
            writer.writerow([
                result.id,
                result.test_case_id,
                test_case_name,
                run.run_number,
                run.success,
                run.response_text,
                run.latency,
                run.prompt_tokens,
                run.completion_tokens,
                run.total_tokens,
                run.cost,
                run.evaluation_score,
                run.evaluation_feedback,
                run.error_message,
                run.timestamp.isoformat()
            ])

        return output.getvalue()

    def cleanup_old_results(self, days: int = 90) -> int:
        """
        Delete results older than specified days.

        Args:
            days: Delete results older than this many days

        Returns:
            Number of results deleted

        Raises:
            Exception: If database operation fails
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)

        try:
            deleted_count = self.db.query(TestResult).filter(
                TestResult.execution_date < cutoff_date
            ).delete(synchronize_session=False)

            self.db.commit()
            return deleted_count

        except Exception as e:
            self.db.rollback()
            raise Exception(f"Failed to cleanup old results: {str(e)}")

    def get_results_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime,
        test_case_id: Optional[int] = None
    ) -> List[TestResult]:
        """
        Get results within a date range.

        Args:
            start_date: Start of date range
            end_date: End of date range
            test_case_id: Optional filter by test case

        Returns:
            List of test results
        """
        query = self.db.query(TestResult).filter(
            and_(
                TestResult.execution_date >= start_date,
                TestResult.execution_date <= end_date
            )
        )

        if test_case_id:
            query = query.filter(TestResult.test_case_id == test_case_id)

        return query.order_by(desc(TestResult.execution_date)).all()

    def get_latest_result(self, test_case_id: int) -> Optional[TestResult]:
        """
        Get the most recent result for a test case.

        Args:
            test_case_id: ID of the test case

        Returns:
            Latest TestResult or None
        """
        return self.db.query(TestResult).filter(
            TestResult.test_case_id == test_case_id
        ).order_by(desc(TestResult.execution_date)).first()
