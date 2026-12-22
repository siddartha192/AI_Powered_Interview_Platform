import asyncio
import logging

import httpx
from fastapi import APIRouter, Depends, HTTPException

from app.schemas.roadmap_generation import (
    RoadmapGenerationRequest,
    RoadmapGenerationResponse,
)
from app.services.company_roadmap_service import (
    create_company_roadmap,
    find_existing_company_roadmap,
)
from app.services.notification_service import create_notification
from app.services.roadmap_generation_service import generate_roadmap_with_gemini
from app.services.web_research_service import search_web
from app.utils.security import require_role

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/company-roadmaps",
    tags=["Company Roadmap Generation"],
)


def _compact_sources(sources: list[dict]) -> list[dict]:
    """Strip bulky extracted webpage bodies before persisting metadata on the roadmap."""
    compact = []
    for item in sources or []:
        compact.append({
            "title": item.get("title", "Untitled source"),
            "url": item.get("url", ""),
            "domain": item.get("domain", ""),
            "snippet": (item.get("snippet") or "")[:600],
            "extracted_text": "",
            "published_date": item.get("published_date"),
            "relevance_score": item.get("relevance_score"),
        })
    return compact


@router.post("/generate", response_model=RoadmapGenerationResponse)
async def generate_company_roadmap(
    request: RoadmapGenerationRequest,
    current_user: dict = Depends(require_role("candidate")),
):
    company_name = request.company_name.strip()
    role_title = request.role_title.strip()
    user_id = str(current_user["_id"])

    if not request.force_regenerate:
        existing = find_existing_company_roadmap(
            company_name=company_name,
            role_title=role_title,
            experience_level=request.experience_level,
        )
        if existing:
            stored_sources = existing.get("research_sources", [])
            return {
                "message": "Loaded existing preparation roadmap for this company and role.",
                "roadmap": existing,
                "research_query": existing.get(
                    "research_query",
                    f"{company_name} {role_title}",
                ),
                "source_count": len(stored_sources),
                "sources": stored_sources,
                "generation_method": "cached_existing_roadmap",
            }

    try:
        research_result = await search_web(
            company_name=company_name,
            role_title=role_title,
            experience_level=request.experience_level,
            skills=request.skills,
        )

        research_sources = research_result.get("sources", [])
        if not research_sources:
            raise ValueError(
                "No public web research sources were found for this company and role."
            )

        generated_data = await asyncio.to_thread(
            generate_roadmap_with_gemini,
            company_name=company_name,
            role_title=role_title,
            experience_level=request.experience_level,
            skills=request.skills,
            research_sources=research_sources,
        )

        compact_sources = _compact_sources(research_sources)
        generated_data["company_name"] = company_name
        generated_data["role_title"] = role_title
        generated_data["experience_level"] = request.experience_level
        generated_data["research_query"] = research_result.get("search_query", "")
        generated_data["research_sources"] = compact_sources
        generated_data["researched_at"] = research_result.get("researched_at")
        generated_data["generation_method"] = "tavily_gemini_ai"
        generated_data["generated_by"] = user_id
        generated_data["source_disclaimer"] = (
            "Generated from public web research and AI synthesis. "
            "Topics reflect general role preparation alongside retrieved sources; "
            "always verify current hiring policies on official company career pages."
        )

        saved_roadmap = create_company_roadmap(generated_data)

        try:
            create_notification(
                user_id=user_id,
                notification_type="roadmap_generated",
                title="Company Roadmap Ready",
                message=f"Your preparation roadmap for {company_name} ({role_title}) has been generated.",
                related_id=saved_roadmap.get("id"),
            )
        except Exception:
            logger.exception("Roadmap created, but notification failed")

        return {
            "message": "Company preparation roadmap generated successfully.",
            "roadmap": saved_roadmap,
            "research_query": research_result.get("search_query", ""),
            "source_count": len(compact_sources),
            "sources": compact_sources,
            "generation_method": "tavily_gemini_ai",
        }

    except ValueError as error:
        raise HTTPException(status_code=503, detail=str(error))

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="Unable to communicate with the web research provider.",
        )

    except Exception as error:
        logger.exception("Failed to generate company roadmap")
        raise HTTPException(
            status_code=500,
            detail=f"Unable to generate company roadmap: {str(error)}",
        )
