"""
API Dependencies for Dependency Injection

This module provides FastAPI dependencies for services and database sessions
to be injected into route handlers.
"""

from typing import Generator
from sqlalchemy.orm import Session
from fastapi import Depends

from database import get_db
from services.test_case_service import TestCaseService
from services.result_service import ResultService
from services.test_runner import TestRunner
from services.evaluation_service import EvaluationService


# Database dependency (re-export for convenience)
def get_database() -> Generator[Session, None, None]:
    """
    Get database session dependency.

    Yields:
        Database session

    Example:
        @app.get("/items")
        def get_items(db: Session = Depends(get_database)):
            return db.query(Item).all()
    """
    yield from get_db()


# Service dependencies
def get_test_case_service(db: Session = Depends(get_database)) -> TestCaseService:
    """
    Get TestCaseService dependency.

    Args:
        db: Database session (injected by FastAPI)

    Returns:
        TestCaseService instance

    Example:
        @app.get("/test-cases")
        def list_test_cases(
            service: TestCaseService = Depends(get_test_case_service)
        ):
            return service.list_test_cases()
    """
    if db is None:
        # This allows the function to be called with a db session directly
        # when used outside of FastAPI dependency injection
        from database import SessionLocal
        db = SessionLocal()
    return TestCaseService(db)


def get_result_service(db: Session = Depends(get_database)) -> ResultService:
    """
    Get ResultService dependency.

    Args:
        db: Database session (injected by FastAPI)

    Returns:
        ResultService instance

    Example:
        @app.get("/results")
        def list_results(
            service: ResultService = Depends(get_result_service)
        ):
            return service.list_results()
    """
    if db is None:
        from database import SessionLocal
        db = SessionLocal()
    return ResultService(db)


def get_test_runner(db: Session = Depends(get_database)) -> TestRunner:
    """
    Get TestRunner dependency.

    Args:
        db: Database session (injected by FastAPI)

    Returns:
        TestRunner instance

    Example:
        @app.post("/tests/run/{test_case_id}")
        async def run_test(
            test_case_id: int,
            runner: TestRunner = Depends(get_test_runner)
        ):
            return await runner.run_test(test_case_id)
    """
    if db is None:
        from database import SessionLocal
        db = SessionLocal()
    return TestRunner(db)


def get_evaluation_service(db: Session = Depends(get_database)) -> EvaluationService:
    """
    Get EvaluationService dependency.

    Args:
        db: Database session (injected by FastAPI)

    Returns:
        EvaluationService instance

    Example:
        @app.get("/evaluation/presets")
        def get_presets(
            service: EvaluationService = Depends(get_evaluation_service)
        ):
            return service.get_available_presets()
    """
    if db is None:
        from database import SessionLocal
        db = SessionLocal()
    return EvaluationService(db)


# Combined dependency for routes that need both db and services
class ServiceDependencies:
    """Container for all service dependencies."""

    def __init__(
        self,
        db: Session,
        test_case_service: TestCaseService,
        result_service: ResultService,
        test_runner: TestRunner,
        evaluation_service: EvaluationService
    ):
        self.db = db
        self.test_case_service = test_case_service
        self.result_service = result_service
        self.test_runner = test_runner
        self.evaluation_service = evaluation_service


def get_services(db: Session = None) -> ServiceDependencies:
    """
    Get all services as a single dependency.

    Args:
        db: Database session (injected by FastAPI)

    Returns:
        ServiceDependencies instance with all services

    Example:
        @app.get("/dashboard")
        def get_dashboard(services: ServiceDependencies = Depends(get_services)):
            test_cases = services.test_case_service.list_test_cases()
            results = services.result_service.list_results()
            return {"test_cases": test_cases, "results": results}
    """
    if db is None:
        from database import SessionLocal
        db = SessionLocal()

    return ServiceDependencies(
        db=db,
        test_case_service=TestCaseService(db),
        result_service=ResultService(db),
        test_runner=TestRunner(db),
        evaluation_service=EvaluationService(db)
    )
