from pydantic import BaseModel, Field
from typing import List


class JobAnalysisRequest(BaseModel):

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


class SkillGapResponse(BaseModel):

    job_title: str

    required_skills: List[str]

    matched_skills: List[str]

    missing_skills: List[str]

    match_percentage: float

    gap_percentage: float

    recommendations: List[str]