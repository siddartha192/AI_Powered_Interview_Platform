
from typing import Any, Literal

from pydantic import BaseModel, Field

from app.schemas.roadmap_research import RoadmapResearchSource


class RoadmapGenerationRequest(BaseModel):
    company_name: str = Field(
        ...,
        min_length=2,
        max_length=100
    )

    role_title: str = Field(
        ...,
        min_length=2,
        max_length=100
    )

    experience_level: Literal[
        "fresher",
        "entry_level",
        "intermediate",
        "experienced"
    ] = "fresher"

    skills: list[str] = Field(
        default_factory=list,
        max_length=20
    )

    force_regenerate: bool = False


class RoadmapGenerationResponse(BaseModel):
    message: str
    roadmap: dict[str, Any]
    research_query: str
    source_count: int
    sources: list[RoadmapResearchSource]
    generation_method: str
