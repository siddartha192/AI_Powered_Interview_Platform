from pydantic import BaseModel, Field
from typing import List, Optional


class JobCreateRequest(BaseModel):

    title: str = Field(min_length=2, max_length=100)

    company_name: str = Field(min_length=2, max_length=100)

    description: str = Field(min_length=20, max_length=10000)

    required_skills: List[str] = Field(
        min_length=1,
        max_length=30
    )

    experience_required: str = "Fresher"

    location: str = "Not specified"

    job_type: str = "Full-time"


class JobUpdateRequest(BaseModel):

    title: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    company_name: Optional[str] = None

    description: Optional[str] = None

    required_skills: Optional[List[str]] = None

    experience_required: Optional[str] = None

    location: Optional[str] = None

    job_type: Optional[str] = None

    status: Optional[str] = None

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date
from pydantic import field_validator


class JobEligibilityFields(BaseModel):
    eligible_degrees: list[str] = Field(default_factory=list, max_length=20)
    eligible_branches: list[str] = Field(default_factory=list, max_length=30)
    graduation_years: list[int] = Field(default_factory=list, max_length=30)
    minimum_cgpa: float | None = Field(default=None, ge=0, le=10, allow_inf_nan=False)
    preferred_skills: list[str] = Field(default_factory=list, max_length=50)

    @field_validator("eligible_degrees", "eligible_branches", "preferred_skills")
    @classmethod
    def clean_labels(cls, values):
        if any(not v.strip() or len(v.strip()) > 100 for v in values):
            raise ValueError("Each entry must contain 1–100 characters")
        return list(dict.fromkeys(v.strip() for v in values))

    @field_validator("graduation_years")
    @classmethod
    def valid_years(cls, values):
        if any(not 1900 <= y <= 2100 for y in values):
            raise ValueError("Graduation years must be between 1900 and 2100")
        return sorted(set(values))


def clean_required_skills(values):
    if values is None:
        return None
    if not values or len(values) > 50 or any(not v.strip() or len(v.strip()) > 100 for v in values):
        raise ValueError("Provide 1–50 skills with 1–100 characters each")
    return list(dict.fromkeys(v.strip() for v in values))


class JobCreate(JobEligibilityFields):
    title: str = Field(min_length=3, max_length=150)
    description: str = Field(min_length=20)
    required_skills: List[str] = Field(
        min_length=1,
        max_length=50
    )
    experience_min: float = Field(default=0, ge=0)
    experience_max: Optional[float] = Field(
        default=None,
        ge=0
    )
    salary_min: Optional[float] = Field(default=None, ge=0)
    salary_max: Optional[float] = Field(default=None, ge=0)
    employment_type: str
    location: str
    application_deadline: Optional[date] = None

    @field_validator("required_skills")
    @classmethod
    def validate_required(cls, values):
        return clean_required_skills(values)


class JobUpdate(JobEligibilityFields):
    title: Optional[str] = Field(default=None, min_length=3)
    description: Optional[str] = Field(default=None, min_length=20)
    required_skills: Optional[List[str]] = None
    experience_min: Optional[float] = Field(default=None, ge=0)
    experience_max: Optional[float] = Field(default=None, ge=0)
    salary_min: Optional[float] = Field(default=None, ge=0)
    salary_max: Optional[float] = Field(default=None, ge=0)
    employment_type: Optional[str] = None
    location: Optional[str] = None
    application_deadline: Optional[date] = None
    status: Optional[str] = None

    @field_validator("required_skills")
    @classmethod
    def validate_required(cls, values):
        return clean_required_skills(values)
