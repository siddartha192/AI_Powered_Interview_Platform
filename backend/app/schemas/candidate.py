
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional


# ---------------------------------
# OLD CANDIDATE CRUD SCHEMAS
# Keep temporarily for compatibility
# ---------------------------------

class CandidateCreate(BaseModel):

    name: str = Field(
        min_length=2,
        max_length=100
    )

    email: str = Field(
        min_length=5,
        max_length=150
    )

    role: str = Field(
        min_length=2,
        max_length=100
    )

    skills: List[str] = Field(
        default_factory=list
    )

    experience_years: int = Field(
        ge=0,
        le=50
    )


class CandidateUpdate(BaseModel):

    name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    email: Optional[str] = Field(
        default=None,
        min_length=5,
        max_length=150
    )

    role: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    skills: Optional[List[str]] = None

    experience_years: Optional[int] = Field(
        default=None,
        ge=0,
        le=50
    )


class CandidateResponse(BaseModel):

    model_config = ConfigDict(
        populate_by_name=True
    )

    id: str = Field(alias="_id")

    name: str
    email: str
    role: str
    skills: List[str]
    experience_years: int


# ---------------------------------
# CANDIDATE PROFILE SCHEMAS
# ---------------------------------

class Education(BaseModel):

    degree: str
    institution: str

    field_of_study: Optional[str] = None
    start_year: Optional[str] = None
    end_year: Optional[str] = None
    grade: Optional[str] = None
    graduation_year: Optional[int] = Field(default=None, ge=1900, le=2100)
    cgpa: Optional[float] = Field(default=None, ge=0, le=10, allow_inf_nan=False)


class Experience(BaseModel):

    company: str
    position: str

    employment_type: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    description: Optional[str] = None


class ProfileLinks(BaseModel):

    linkedIn: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None


class CandidateProfileUpdate(BaseModel):

    phone: Optional[str] = Field(
        default=None,
        max_length=200
    )

    location: Optional[str] = Field(
        default=None,
        max_length=150
    )

    headline: Optional[str] = Field(
        default=None,
        max_length=200
    )

    summary: Optional[str] = Field(
        default=None,
        max_length=2000
    )

    skills: Optional[List[str]] = None

    experience_years: Optional[float] = Field(default=None, ge=0, le=60, allow_inf_nan=False)
    education: Optional[List[Education]] = None

    experience: Optional[List[Experience]] = None

    links: Optional[ProfileLinks] = None


class CandidateProfileResponse(BaseModel):

    model_config = ConfigDict(
        populate_by_name=True
    )

    id: str = Field(alias="_id")

    user_id: str

    phone: Optional[str] = None
    location: Optional[str] = None
    headline: Optional[str] = None
    summary: Optional[str] = None

    skills: List[str] = Field(
        default_factory=list
    )

    experience_years: Optional[float] = Field(default=None, ge=0, le=60, allow_inf_nan=False)
    education: List[Education] = Field(
        default_factory=list
    )

    experience: List[Experience] = Field(
        default_factory=list
    )

    links: ProfileLinks = Field(
        default_factory=ProfileLinks
    )
