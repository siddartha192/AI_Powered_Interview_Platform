from typing import Literal

from pydantic import BaseModel, Field, field_validator

SkillStatus = Literal[
    "missing", "needs_improvement", "unverified", "developing", "strong"
]


class PreparationPlanRequest(BaseModel):
    target_role: str = Field(min_length=2, max_length=100)
    required_skills: list[str] = Field(min_length=1, max_length=30)
    days: int = Field(default=7, ge=1, le=30)
    minutes_per_day: int = Field(default=60, ge=15, le=180)

    @field_validator("target_role", mode="before")
    @classmethod
    def strip_role(cls, value):
        return value.strip() if isinstance(value, str) else value

    @field_validator("required_skills")
    @classmethod
    def clean_skills(cls, values):
        cleaned = []
        for value in values:
            value = value.strip()
            if not value or len(value) > 100:
                raise ValueError("Each skill must contain 1–100 characters")
            if value.casefold() not in {item.casefold() for item in cleaned}:
                cleaned.append(value)
        if not cleaned:
            raise ValueError("Provide at least one required skill")
        return cleaned


class PreparationTask(BaseModel):
    title: str
    minutes: int
    instruction: str


class PreparationDay(BaseModel):
    day: int
    skill: str
    status: SkillStatus
    score: float | None = None
    tasks: list[PreparationTask]
    evidence_goal: str


class PreparationPlanResponse(BaseModel):
    target_role: str
    days: int
    minutes_per_day: int
    total_minutes: int
    readiness_score: float
    skill_coverage_percentage: float
    assessment_coverage_percentage: float
    priority_skills: list[str]
    unscheduled_skills: list[str]
    required_skills: list[str]
    schedule: list[PreparationDay]
    generation_method: Literal["skill_evidence_rules"]
