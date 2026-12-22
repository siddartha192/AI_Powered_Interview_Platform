from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    field_validator
)


SkillLevel = Literal[
    "strong",
    "developing",
    "needs_improvement",
    "resume_listed",
    "self_reported"
]


class SkillDetail(BaseModel):

    skill_name: str

    score: float | None = None

    level: SkillLevel

    category: str = "Technical & Domain"

    interview_count: int = 0

    coding_count: int = 0

    interview_average_score: float | None = None

    coding_average_score: float | None = None

    resume_evidence: bool = False

    profile_evidence: bool = False


class SkillProfileResponse(BaseModel):

    user_id: str

    skills: list[SkillDetail]

    overall_score: float | None = None

    strengths: list[str] = Field(
        default_factory=list
    )

    improvement_areas: list[str] = Field(
        default_factory=list
    )

    missing_skills_from_analyses: list[str] = Field(
        default_factory=list
    )

    skill_categories: dict[str, list[str]] = Field(
        default_factory=dict
    )

    total_coding_submissions: int = 0

    coding_average_score: float | None = None

    roadmap_completed_topics: int = 0

    roadmap_in_progress_topics: int = 0

    updated_at: datetime | None = None


class SkillProfileRebuildResponse(BaseModel):

    message: str

    profile: SkillProfileResponse


class SkillGapAnalysisRequest(BaseModel):

    target_role: str = Field(
        min_length=2,
        max_length=120
    )

    required_skills: list[str] = Field(
        min_length=1,
        max_length=30
    )

    @field_validator("target_role", mode="before")
    @classmethod
    def clean_target_role(cls, value):

        if isinstance(value, str):
            return value.strip()

        return value

    @field_validator("required_skills")
    @classmethod
    def clean_required_skills(cls, skills):

        cleaned = []
        seen = set()

        for skill in skills:

            skill = skill.strip()

            if not skill:
                continue

            if len(skill) > 100:
                raise ValueError(
                    "Skill names must not exceed 100 characters."
                )

            key = skill.casefold()

            if key not in seen:

                cleaned.append(skill)
                seen.add(key)

        if not cleaned:

            raise ValueError(
                "At least one valid required skill is needed."
            )

        return cleaned


class SkillGapBreakdown(BaseModel):

    skill: str

    status: Literal[
        "strong",
        "developing",
        "unverified",
        "needs_improvement",
        "missing"
    ]

    score: float | None = None

    recommendation: str


class SkillGapAnalysisResponse(BaseModel):

    target_role: str

    readiness_score: float

    skill_coverage_percentage: float

    assessment_coverage_percentage: float

    matched_skills: list[str]

    developing_skills: list[str]

    unverified_skills: list[str]

    weak_skills: list[str]

    missing_skills: list[str]

    skill_breakdown: list[SkillGapBreakdown]

    recommendations: list[str]

    profile_overall_score: float | None = None