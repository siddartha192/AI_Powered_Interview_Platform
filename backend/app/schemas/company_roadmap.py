
from typing import List, Optional, Literal
from pydantic import BaseModel, Field


# --------------------------------------------------
# ROADMAP TOPIC
# --------------------------------------------------

class RoadmapTopicCreate(BaseModel):

    title: str = Field(
        min_length=2,
        max_length=150
    )

    description: str = Field(
        default="",
        max_length=2000
    )

    resources: List[str] = Field(
        default_factory=list
    )

    estimated_hours: int = Field(
        default=2,
        ge=1,
        le=200
    )

    is_mandatory: bool = True


# --------------------------------------------------
# ROADMAP PHASE
# --------------------------------------------------

class RoadmapPhaseCreate(BaseModel):

    phase_title: str = Field(
        min_length=2,
        max_length=150
    )

    description: str = Field(
        default="",
        max_length=2000
    )

    topics: List[RoadmapTopicCreate] = Field(
        min_length=1
    )


# --------------------------------------------------
# CREATE COMPANY ROADMAP
# --------------------------------------------------

class CompanyRoadmapCreate(BaseModel):

    company_name: str = Field(
        min_length=2,
        max_length=100
    )

    role_title: str = Field(
        min_length=2,
        max_length=100
    )

    description: str = Field(
        default="",
        max_length=3000
    )

    difficulty: Literal[
        "beginner",
        "intermediate",
        "advanced"
    ] = "intermediate"

    duration_weeks: int = Field(
        default=8,
        ge=1,
        le=52
    )

    skills: List[str] = Field(
        default_factory=list
    )

    phases: List[RoadmapPhaseCreate] = Field(
        min_length=1
    )


# --------------------------------------------------
# UPDATE COMPANY ROADMAP
# --------------------------------------------------

class CompanyRoadmapUpdate(BaseModel):

    description: Optional[str] = Field(
        default=None,
        max_length=3000
    )

    difficulty: Optional[
        Literal[
            "beginner",
            "intermediate",
            "advanced"
        ]
    ] = None

    duration_weeks: Optional[int] = Field(
        default=None,
        ge=1,
        le=52
    )

    skills: Optional[List[str]] = None

    phases: Optional[List[RoadmapPhaseCreate]] = None


# --------------------------------------------------
# CANDIDATE TOPIC PROGRESS
# --------------------------------------------------

class RoadmapProgressUpdate(BaseModel):

    topic_id: str = Field(
        min_length=1
    )

    status: Literal[
        "not_started",
        "in_progress",
        "completed"
    ]


# --------------------------------------------------
# ROADMAP RESPONSE
# --------------------------------------------------

class CompanyRoadmapResponse(BaseModel):

    id: str
    company_name: str
    role_title: str
    description: str
    difficulty: str
    duration_weeks: int
    skills: List[str]
    phases: List[dict]
    created_at: Optional[str] = None
