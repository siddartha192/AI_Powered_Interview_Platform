from pydantic import BaseModel, Field
from typing import List, Optional, Literal


class InterviewCreate(BaseModel):
    candidate_id: str
    role: str
    scheduled_at: Optional[str] = None


class InterviewSessionRequest(BaseModel):
    job_title: str = Field(
        min_length=2,
        max_length=100
    )

    interview_type: Literal[
        "technical",
        "hr",
        "mixed"
    ] = "technical"

    difficulty: Literal[
        "easy",
        "medium",
        "hard"
    ] = "medium"

    skills: List[str] = Field(
        default_factory=list
    )

    number_of_questions: int = Field(
        default=5,
        ge=1,
        le=10
    )

    resume_id: Optional[str] = None

    personalize: bool = False

    max_adaptive_questions: int = Field(
        default=3,
        ge=0,
        le=3
    )


class InterviewQuestionResponse(BaseModel):
    question_id: str
    question: str
    skill: str
    category: str
    difficulty: str


class InterviewAnswerRequest(BaseModel):
    question_id: str = Field(
        min_length=1
    )

    answer_text: str = Field(
        min_length=1,
        max_length=10000
    )
