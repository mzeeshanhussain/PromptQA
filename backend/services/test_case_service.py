"""
Test Case Service for CRUD Operations

This module provides the TestCaseService class for managing test cases,
including create, read, update, delete, list, and duplicate operations.
"""

from datetime import datetime
from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, desc

from models.database_models import TestCase, EvaluationType
from models.pydantic_models import TestCaseCreate, TestCaseUpdate


class TestCaseService:
    """
    Service for managing test cases with full CRUD operations.

    This service provides a clean interface for creating, reading, updating,
    and deleting test cases with proper validation and error handling.
    """

    def __init__(self, db: Session):
        """
        Initialize the test case service.

        Args:
            db: Database session for operations
        """
        self.db = db

    def create_test_case(self, test_case_data: TestCaseCreate, created_by: Optional[str] = None) -> TestCase:
        """
        Create a new test case.

        Args:
            test_case_data: Pydantic model with test case data
            created_by: Optional user identifier

        Returns:
            Created TestCase database model

        Raises:
            ValueError: If validation fails
            Exception: If database operation fails
        """
        try:
            # Extract evaluation config if provided
            evaluation_type = EvaluationType.NONE
            evaluation_model_provider = None
            evaluation_model = None
            expected_output = None
            evaluation_criteria = None
            evaluation_preset = None

            if test_case_data.evaluation:
                evaluation_type = EvaluationType(test_case_data.evaluation.type)
                evaluation_model_provider = test_case_data.evaluation.model_provider
                evaluation_model = test_case_data.evaluation.model
                expected_output = test_case_data.evaluation.expected_output
                evaluation_preset = test_case_data.evaluation.preset

                # Convert criteria to dict format if provided
                if test_case_data.evaluation.criteria:
                    evaluation_criteria = [
                        {
                            "name": c.name,
                            "description": c.description,
                            "weight": c.weight
                        }
                        for c in test_case_data.evaluation.criteria
                    ]

            # Convert conversation history to dict format if provided
            conversation_history = None
            if test_case_data.conversation_history:
                conversation_history = [
                    {"role": msg.role, "content": msg.content}
                    for msg in test_case_data.conversation_history
                ]

            # Create test case
            test_case = TestCase(
                name=test_case_data.name,
                description=test_case_data.description,
                type=test_case_data.type,
                provider=test_case_data.provider,
                model=test_case_data.model,
                system_prompt=test_case_data.system_prompt,
                global_prompt=test_case_data.global_prompt,
                conversation_history=conversation_history,
                prompt=test_case_data.prompt,
                runs=test_case_data.runs,
                temperature=test_case_data.temperature,
                max_tokens=test_case_data.max_tokens,
                top_p=test_case_data.top_p,
                additional_params=test_case_data.additional_params,
                evaluation_type=evaluation_type,
                evaluation_model_provider=evaluation_model_provider,
                evaluation_model=evaluation_model,
                expected_output=expected_output,
                evaluation_criteria=evaluation_criteria,
                evaluation_preset=evaluation_preset,
                tags=test_case_data.tags,
                created_by=created_by
            )

            self.db.add(test_case)
            self.db.commit()
            self.db.refresh(test_case)

            return test_case

        except Exception as e:
            self.db.rollback()
            raise Exception(f"Failed to create test case: {str(e)}")

    def get_test_case(self, test_case_id: int) -> Optional[TestCase]:
        """
        Get a test case by ID.

        Args:
            test_case_id: ID of the test case

        Returns:
            TestCase or None if not found
        """
        return self.db.query(TestCase).filter(TestCase.id == test_case_id).first()

    def list_test_cases(
        self,
        skip: int = 0,
        limit: int = 100,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        tags: Optional[List[str]] = None,
        search: Optional[str] = None,
        evaluation_type: Optional[str] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc"
    ) -> tuple[List[TestCase], int]:
        """
        List test cases with filtering, pagination, and sorting.

        Args:
            skip: Number of records to skip (pagination)
            limit: Maximum number of records to return
            provider: Filter by provider
            model: Filter by model
            tags: Filter by tags (test cases with any of these tags)
            search: Search in name and description
            evaluation_type: Filter by evaluation type
            sort_by: Field to sort by (created_at, updated_at, name)
            sort_order: Sort order (asc, desc)

        Returns:
            Tuple of (test_cases_list, total_count)
        """
        query = self.db.query(TestCase)

        # Apply filters
        if provider:
            query = query.filter(TestCase.provider == provider)

        if model:
            query = query.filter(TestCase.model == model)

        if evaluation_type:
            query = query.filter(TestCase.evaluation_type == EvaluationType(evaluation_type))

        if tags:
            # Filter by tags (test case has any of the provided tags)
            tag_filters = [TestCase.tags.contains([tag]) for tag in tags]
            query = query.filter(or_(*tag_filters))

        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                or_(
                    TestCase.name.ilike(search_pattern),
                    TestCase.description.ilike(search_pattern),
                    TestCase.prompt.ilike(search_pattern)
                )
            )

        # Get total count before pagination
        total_count = query.count()

        # Apply sorting
        sort_column = getattr(TestCase, sort_by, TestCase.created_at)
        if sort_order.lower() == "desc":
            query = query.order_by(desc(sort_column))
        else:
            query = query.order_by(sort_column)

        # Apply pagination
        test_cases = query.offset(skip).limit(limit).all()

        return test_cases, total_count

    def update_test_case(self, test_case_id: int, update_data: TestCaseUpdate) -> Optional[TestCase]:
        """
        Update an existing test case.

        Args:
            test_case_id: ID of the test case to update
            update_data: Pydantic model with update data

        Returns:
            Updated TestCase or None if not found

        Raises:
            Exception: If database operation fails
        """
        test_case = self.get_test_case(test_case_id)
        if not test_case:
            return None

        try:
            # Update basic fields
            update_dict = update_data.model_dump(exclude_unset=True, exclude={"evaluation"})

            # Handle conversation history conversion
            if "conversation_history" in update_dict and update_dict["conversation_history"]:
                update_dict["conversation_history"] = [
                    {"role": msg.role, "content": msg.content}
                    for msg in update_data.conversation_history
                ]

            # Handle evaluation config update
            if update_data.evaluation:
                update_dict["evaluation_type"] = EvaluationType(update_data.evaluation.type)
                update_dict["evaluation_model_provider"] = update_data.evaluation.model_provider
                update_dict["evaluation_model"] = update_data.evaluation.model
                update_dict["expected_output"] = update_data.evaluation.expected_output
                update_dict["evaluation_preset"] = update_data.evaluation.preset

                # Convert criteria
                if update_data.evaluation.criteria:
                    update_dict["evaluation_criteria"] = [
                        {
                            "name": c.name,
                            "description": c.description,
                            "weight": c.weight
                        }
                        for c in update_data.evaluation.criteria
                    ]
                else:
                    update_dict["evaluation_criteria"] = None

            # Update fields
            for key, value in update_dict.items():
                if hasattr(test_case, key):
                    setattr(test_case, key, value)

            # Update timestamp
            test_case.updated_at = datetime.utcnow()

            self.db.commit()
            self.db.refresh(test_case)

            return test_case

        except Exception as e:
            self.db.rollback()
            raise Exception(f"Failed to update test case: {str(e)}")

    def delete_test_case(self, test_case_id: int) -> bool:
        """
        Delete a test case.

        This will cascade delete all associated test results and run responses.

        Args:
            test_case_id: ID of the test case to delete

        Returns:
            True if deleted, False if not found

        Raises:
            Exception: If database operation fails
        """
        test_case = self.get_test_case(test_case_id)
        if not test_case:
            return False

        try:
            self.db.delete(test_case)
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            raise Exception(f"Failed to delete test case: {str(e)}")

    def duplicate_test_case(self, test_case_id: int, new_name: Optional[str] = None) -> Optional[TestCase]:
        """
        Duplicate an existing test case.

        Creates a copy of the test case with a new name.
        Results and run history are not copied.

        Args:
            test_case_id: ID of the test case to duplicate
            new_name: Optional new name (defaults to "Copy of {original_name}")

        Returns:
            Duplicated TestCase or None if original not found

        Raises:
            Exception: If database operation fails
        """
        original = self.get_test_case(test_case_id)
        if not original:
            return None

        try:
            # Create duplicate
            duplicate = TestCase(
                name=new_name or f"Copy of {original.name}",
                description=original.description,
                type=original.type,
                provider=original.provider,
                model=original.model,
                system_prompt=original.system_prompt,
                global_prompt=original.global_prompt,
                conversation_history=original.conversation_history,
                prompt=original.prompt,
                runs=original.runs,
                temperature=original.temperature,
                max_tokens=original.max_tokens,
                top_p=original.top_p,
                additional_params=original.additional_params,
                evaluation_type=original.evaluation_type,
                evaluation_model_provider=original.evaluation_model_provider,
                evaluation_model=original.evaluation_model,
                expected_output=original.expected_output,
                evaluation_criteria=original.evaluation_criteria,
                evaluation_preset=original.evaluation_preset,
                tags=original.tags,
                created_by=original.created_by
            )

            self.db.add(duplicate)
            self.db.commit()
            self.db.refresh(duplicate)

            return duplicate

        except Exception as e:
            self.db.rollback()
            raise Exception(f"Failed to duplicate test case: {str(e)}")

    def bulk_delete_test_cases(self, test_case_ids: List[int]) -> int:
        """
        Delete multiple test cases.

        Args:
            test_case_ids: List of test case IDs to delete

        Returns:
            Number of test cases deleted

        Raises:
            Exception: If database operation fails
        """
        try:
            deleted_count = self.db.query(TestCase).filter(
                TestCase.id.in_(test_case_ids)
            ).delete(synchronize_session=False)

            self.db.commit()
            return deleted_count

        except Exception as e:
            self.db.rollback()
            raise Exception(f"Failed to bulk delete test cases: {str(e)}")

    def get_test_cases_by_provider(self, provider: str) -> List[TestCase]:
        """
        Get all test cases for a specific provider.

        Args:
            provider: Provider name

        Returns:
            List of test cases
        """
        return self.db.query(TestCase).filter(TestCase.provider == provider).all()

    def get_test_cases_by_tags(self, tags: List[str], match_all: bool = False) -> List[TestCase]:
        """
        Get test cases by tags.

        Args:
            tags: List of tags to filter by
            match_all: If True, test case must have all tags. If False, any tag matches.

        Returns:
            List of test cases
        """
        if match_all:
            # Test case must have all tags
            query = self.db.query(TestCase)
            for tag in tags:
                query = query.filter(TestCase.tags.contains([tag]))
            return query.all()
        else:
            # Test case must have at least one tag
            tag_filters = [TestCase.tags.contains([tag]) for tag in tags]
            return self.db.query(TestCase).filter(or_(*tag_filters)).all()

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about test cases.

        Returns:
            Dictionary with statistics:
                - total_count: Total number of test cases
                - by_provider: Count by provider
                - by_evaluation_type: Count by evaluation type
                - by_type: Count by test type
        """
        total_count = self.db.query(TestCase).count()

        # Count by provider
        from sqlalchemy import func
        provider_counts = self.db.query(
            TestCase.provider,
            func.count(TestCase.id)
        ).group_by(TestCase.provider).all()

        # Count by evaluation type
        eval_type_counts = self.db.query(
            TestCase.evaluation_type,
            func.count(TestCase.id)
        ).group_by(TestCase.evaluation_type).all()

        # Count by test type
        type_counts = self.db.query(
            TestCase.type,
            func.count(TestCase.id)
        ).group_by(TestCase.type).all()

        return {
            "total_count": total_count,
            "by_provider": {provider: count for provider, count in provider_counts},
            "by_evaluation_type": {
                eval_type.value: count for eval_type, count in eval_type_counts
            },
            "by_type": {test_type: count for test_type, count in type_counts}
        }

    def validate_test_case_name(self, name: str, exclude_id: Optional[int] = None) -> bool:
        """
        Check if a test case name is unique.

        Args:
            name: Test case name to check
            exclude_id: Optional test case ID to exclude (for updates)

        Returns:
            True if name is unique, False otherwise
        """
        query = self.db.query(TestCase).filter(TestCase.name == name)

        if exclude_id:
            query = query.filter(TestCase.id != exclude_id)

        return query.count() == 0

    def search_test_cases(self, query: str, limit: int = 20) -> List[TestCase]:
        """
        Full-text search across test cases.

        Searches in name, description, and prompt fields.

        Args:
            query: Search query
            limit: Maximum number of results

        Returns:
            List of matching test cases
        """
        search_pattern = f"%{query}%"

        results = self.db.query(TestCase).filter(
            or_(
                TestCase.name.ilike(search_pattern),
                TestCase.description.ilike(search_pattern),
                TestCase.prompt.ilike(search_pattern),
                TestCase.system_prompt.ilike(search_pattern)
            )
        ).limit(limit).all()

        return results
