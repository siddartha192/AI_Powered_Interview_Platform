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