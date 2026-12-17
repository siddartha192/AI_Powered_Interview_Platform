
from typing import Literal

from pydantic import BaseModel, Field


class RoadmapResearchRequest(BaseModel):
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


class RoadmapResearchSource(BaseModel):
    title: str
    url: str
    domain: str
    snippet: str = ""
    extracted_text: str = ""
    published_date: str | None = None
    relevance_score: float | None = None


class RoadmapResearchResponse(BaseModel):
    company_name: str
    role_title: str
    experience_level: str
    search_query: str
    source_count: int
    sources: list[RoadmapResearchSource]
    researched_at: str
