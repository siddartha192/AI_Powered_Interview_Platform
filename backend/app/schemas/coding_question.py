from pydantic import BaseModel, Field
from typing import List, Dict, Optional


class CodingTestCase(BaseModel):
    input: str
    expected_output: str
    marks: float = Field(default=1, gt=0)


class CodingQuestionCreate(BaseModel):
    title: str
    description: str
    difficulty: str
    topics: List[str] = Field(default_factory=list)
    constraints: List[str] = Field(default_factory=list)
    supported_languages: List[str] = Field(default_factory=list)
    sample_test_cases: List[CodingTestCase] = Field(
        default_factory=list
    )
    hidden_test_cases: List[CodingTestCase] = Field(
        default_factory=list
    )
    starter_code: Dict[str, str] = Field(
        default_factory=dict
    )


class CodingQuestionResponse(BaseModel):
    id: str
    title: str
    description: str
    difficulty: str
    topics: List[str]
    constraints: List[str]
    supported_languages: List[str]
    sample_test_cases: List[CodingTestCase]
    starter_code: Dict[str, str]