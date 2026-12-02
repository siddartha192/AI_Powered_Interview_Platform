from pydantic import BaseModel
from typing import List


class TestCase(BaseModel):
    input: str
    expected_output: str
    marks: float = 1


class CodingEvaluationRequest(BaseModel):
    question_id: str
    actual_outputs: List[str]


class CodingEvaluationResponse(BaseModel):
    total_test_cases: int
    test_cases_passed: int
    test_cases_failed: int
    score: float
    status: str