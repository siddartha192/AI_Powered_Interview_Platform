from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class CodingSubmissionRequest(BaseModel):
    question_id: str
    language: str
    source_code: str = Field(
        min_length=1,
        max_length=50000
    )


class CodingSubmissionResponse(BaseModel):
    id: str
    question_id: str
    language: str
    status: str
    score: float
    test_cases_passed: int
    total_test_cases: int
    execution_time_ms: Optional[float] = None
    memory_kb: Optional[float] = None
    submitted_at: Optional[datetime] = None