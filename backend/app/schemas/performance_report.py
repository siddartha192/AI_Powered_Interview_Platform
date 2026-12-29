
from datetime import datetime

from pydantic import BaseModel, Field


class AssessmentSummary(BaseModel):
    total_attempts: int = 0
    assessed_attempts: int = 0
    average_score: float | None = None


class SkillPerformance(BaseModel):
    skill_name: str
    score: float | None = None
    level: str


class PerformanceReportResponse(BaseModel):
    generated_at: datetime

    assessment_score: float | None = None
    assessed_modules: int = 0
    assessment_coverage: float = 0

    interview: AssessmentSummary
    coding: AssessmentSummary

    total_resumes: int = 0
    total_resume_analyses: int = 0

    total_skills: int = 0
    assessed_skills: int = 0
    overall_skill_score: float | None = None

    skills: list[SkillPerformance] = Field(
        default_factory=list
    )

    strengths: list[str] = Field(
        default_factory=list
    )

    improvement_areas: list[str] = Field(
        default_factory=list
    )

    roadmap_completed_topics: int = 0
    roadmap_in_progress_topics: int = 0

    total_applications: int = 0

    application_status_counts: dict[str, int] = Field(
        default_factory=dict
    )

    recommendations: list[str] = Field(
        default_factory=list
    )
