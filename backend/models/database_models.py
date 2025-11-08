"""
SQLAlchemy Database Models

This module defines the ORM models for the PromptQA database schema including
test cases, test results, and individual run responses.
"""

from datetime import datetime
from typing import List, Optional
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Float, JSON,
    ForeignKey, Enum as SQLEnum, Boolean
)
from sqlalchemy.orm import relationship
import enum

from database import Base


class EvaluationType(enum.Enum):
    """Evaluation strategy types."""
    CRITERIA = "criteria"
    EXPECTED_OUTPUT = "expected_output"
    NONE = "none"


class TestStatus(enum.Enum):
    """Test execution status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TestCase(Base):
    """
    TestCase model representing a single test case with configuration.

    A test case includes the prompt, model configuration, evaluation settings,
    and tracks all test runs and their results.
    """
    __tablename__ = "test_cases"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # Basic information
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)

    # Test type and model configuration
    type = Column(String(50), nullable=False, default="single")  # single, comparison, etc.
    provider = Column(String(100), nullable=False)  # openai, anthropic, google, etc.
    model = Column(String(255), nullable=False)  # gpt-4, claude-3-opus, etc.

    # Prompt configuration
    system_prompt = Column(Text, nullable=True)
    global_prompt = Column(Text, nullable=True)
    conversation_history = Column(JSON, nullable=True)  # List of {role, content} messages
    prompt = Column(Text, nullable=False)  # The actual test prompt

    # Test execution settings
    runs = Column(Integer, nullable=False, default=1)  # Number of times to run test
    temperature = Column(Float, nullable=True)
    max_tokens = Column(Integer, nullable=True)
    top_p = Column(Float, nullable=True)
    additional_params = Column(JSON, nullable=True)  # Additional model-specific parameters

    # Evaluation configuration
    evaluation_type = Column(
        SQLEnum(EvaluationType),
        nullable=False,
        default=EvaluationType.NONE
    )
    evaluation_model_provider = Column(String(100), nullable=True)
    evaluation_model = Column(String(255), nullable=True)
    expected_output = Column(Text, nullable=True)  # For expected_output evaluation
    evaluation_criteria = Column(JSON, nullable=True)  # List of criteria objects
    evaluation_preset = Column(String(100), nullable=True)  # Preset name if used

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    created_by = Column(String(255), nullable=True)  # User identification if needed
    tags = Column(JSON, nullable=True)  # List of tags for organization

    # Relationships
    results = relationship("TestResult", back_populates="test_case", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<TestCase(id={self.id}, name='{self.name}', provider='{self.provider}', model='{self.model}')>"


class TestResult(Base):
    """
    TestResult model representing aggregated results for a test case execution.

    Contains summary statistics, average metrics, and links to individual run responses.
    """
    __tablename__ = "test_results"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # Foreign key to test case
    test_case_id = Column(Integer, ForeignKey("test_cases.id", ondelete="CASCADE"), nullable=False, index=True)

    # Execution metadata
    status = Column(SQLEnum(TestStatus), nullable=False, default=TestStatus.PENDING, index=True)
    execution_date = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    completed_at = Column(DateTime, nullable=True)

    # Run statistics
    total_runs = Column(Integer, nullable=False)
    successful_runs = Column(Integer, nullable=False, default=0)
    failed_runs = Column(Integer, nullable=False, default=0)

    # Timing aggregates (in seconds)
    avg_latency = Column(Float, nullable=True)
    min_latency = Column(Float, nullable=True)
    max_latency = Column(Float, nullable=True)
    total_latency = Column(Float, nullable=True)

    # Token usage aggregates
    avg_prompt_tokens = Column(Float, nullable=True)
    avg_completion_tokens = Column(Float, nullable=True)
    avg_total_tokens = Column(Float, nullable=True)
    total_prompt_tokens = Column(Integer, nullable=True)
    total_completion_tokens = Column(Integer, nullable=True)
    total_tokens = Column(Integer, nullable=True)

    # Cost aggregates (in USD)
    avg_cost = Column(Float, nullable=True)
    total_cost = Column(Float, nullable=True)

    # Evaluation aggregates
    avg_evaluation_score = Column(Float, nullable=True)
    min_evaluation_score = Column(Float, nullable=True)
    max_evaluation_score = Column(Float, nullable=True)
    evaluation_breakdown = Column(JSON, nullable=True)  # Detailed score breakdowns

    # Consistency metrics
    consistency_score = Column(Float, nullable=True)  # 0-1 measure of response similarity
    response_diversity = Column(Float, nullable=True)  # Measure of response variation

    # Error information
    error_message = Column(Text, nullable=True)
    error_details = Column(JSON, nullable=True)

    # Additional metadata (renamed to avoid SQLAlchemy conflict)
    extra_data = Column(JSON, nullable=True)  # Flexible field for additional data

    # Relationships
    test_case = relationship("TestCase", back_populates="results")
    run_responses = relationship("TestRunResponse", back_populates="test_result", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<TestResult(id={self.id}, test_case_id={self.test_case_id}, status='{self.status.value}', runs={self.successful_runs}/{self.total_runs})>"


class TestRunResponse(Base):
    """
    TestRunResponse model representing a single run's response and evaluation.

    Stores individual response data, timing, tokens, cost, and evaluation results
    for each execution of a test case.
    """
    __tablename__ = "test_run_responses"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # Foreign key to test result
    test_result_id = Column(Integer, ForeignKey("test_results.id", ondelete="CASCADE"), nullable=False, index=True)

    # Run information
    run_number = Column(Integer, nullable=False)  # 1-indexed run number
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    success = Column(Boolean, nullable=False, default=True)

    # Response data
    response_text = Column(Text, nullable=True)
    raw_response = Column(JSON, nullable=True)  # Full API response

    # Timing (in seconds)
    latency = Column(Float, nullable=True)

    # Token usage
    prompt_tokens = Column(Integer, nullable=True)
    completion_tokens = Column(Integer, nullable=True)
    total_tokens = Column(Integer, nullable=True)

    # Cost (in USD)
    cost = Column(Float, nullable=True)

    # Model information (captured at runtime)
    model_used = Column(String(255), nullable=True)
    provider_used = Column(String(100), nullable=True)

    # Evaluation results
    evaluation_score = Column(Float, nullable=True)
    evaluation_details = Column(JSON, nullable=True)  # Detailed evaluation breakdown
    evaluation_feedback = Column(Text, nullable=True)

    # Error information
    error_message = Column(Text, nullable=True)
    error_type = Column(String(100), nullable=True)
    error_details = Column(JSON, nullable=True)

    # Additional metadata (renamed to avoid SQLAlchemy conflict)
    extra_data = Column(JSON, nullable=True)

    # Relationships
    test_result = relationship("TestResult", back_populates="run_responses")

    def __repr__(self) -> str:
        return f"<TestRunResponse(id={self.id}, test_result_id={self.test_result_id}, run_number={self.run_number}, success={self.success})>"


# Create indexes for better query performance
from sqlalchemy import Index

# Composite indexes for common query patterns
Index('idx_test_cases_provider_model', TestCase.provider, TestCase.model)
Index('idx_test_results_case_date', TestResult.test_case_id, TestResult.execution_date)
Index('idx_test_results_status_date', TestResult.status, TestResult.execution_date)
Index('idx_run_responses_result_run', TestRunResponse.test_result_id, TestRunResponse.run_number)
