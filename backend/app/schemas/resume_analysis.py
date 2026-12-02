from pydantic import BaseModel, Field
from typing import List, Optional


class ResumeAnalysisRequest(BaseModel):

    job_title: str = Field(
        min_length=2,
        max_length=150
    )

    job_description: str = Field(
        min_length=30,
        max_length=10000
    )

    required_skills: List[str] = Field(
        min_length=1
    )


class ResumeAnalysisResponse(BaseModel):

    resume_id: str

    job_title: str

    required_skills: List[str]

    matched_skills: List[str]

    missing_skills: List[str]

    skill_match_percentage: float

    keyword_match_percentage: float

    overall_match_score: float

    recommendations: List[str]