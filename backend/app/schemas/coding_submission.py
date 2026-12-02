from pydantic import BaseModel
from typing import Optional
from datetime import datetime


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