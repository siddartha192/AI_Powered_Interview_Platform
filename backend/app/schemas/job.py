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


class JobCreate(BaseModel):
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


class JobUpdate(BaseModel):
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