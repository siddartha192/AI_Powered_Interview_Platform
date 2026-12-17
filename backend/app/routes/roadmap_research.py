
from fastapi import APIRouter, Depends, HTTPException
import httpx

from app.schemas.roadmap_research import (
    RoadmapResearchRequest,
    RoadmapResearchResponse
)

from app.services.web_research_service import search_web

from app.utils.security import require_role


router = APIRouter(
    prefix="/company-roadmaps",
    tags=["Company Roadmap Research"]
)


@router.post(
    "/research",
    response_model=RoadmapResearchResponse
)
async def research_company_roadmap(
    request: RoadmapResearchRequest,
    current_user=Depends(require_role("candidate"))
):

    try:

        research_result = await search_web(
            company_name=request.company_name,
            role_title=request.role_title,
            experience_level=request.experience_level,
            skills=request.skills
        )

        return {
            "company_name": request.company_name,
            "role_title": request.role_title,
            "experience_level": request.experience_level,
            "search_query": research_result["search_query"],
            "source_count": research_result["source_count"],
            "sources": research_result["sources"],
            "researched_at": research_result["researched_at"]
        }

    except ValueError as error:

        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except httpx.HTTPError:

        raise HTTPException(
            status_code=502,
            detail="Unable to communicate with the web research provider."
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during web research."
        )
