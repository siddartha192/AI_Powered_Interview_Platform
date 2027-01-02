from pydantic import BaseModel, Field


class JobRecommendationItem(BaseModel):

    job_id: str
    title: str
    company_name: str | None = None
    location: str | None = None
    employment_type: str | None = None
    required_skills: list[str] = Field(
        default_factory=list
    )
    matched_skills: list[str] = Field(
        default_factory=list
    )
    missing_skills: list[str] = Field(
        default_factory=list
    )
    unverified_skills: list[str] = Field(
        default_factory=list
    )
    skill_compatibility: float
    demonstrated_readiness: float
    assessment_coverage: float
    recommendation_score: float
    recommendation_reason: str
    eligibility: dict = Field(default_factory=dict)
    preferred_skills: list[str] = Field(default_factory=list)
    matched_preferred_skills: list[str] = Field(default_factory=list)
    already_applied: bool = False
    application_status: str | None = None

class JobRecommendationResponse(BaseModel):
    total_recommendations: int
    total_candidate_skills: int
    recommendations: list[JobRecommendationItem]