
import logging

from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import (
    get_current_user,
    require_role
)

from app.schemas.company_roadmap import (
    CompanyRoadmapCreate,
    CompanyRoadmapUpdate,
    RoadmapProgressUpdate
)

from app.services.company_roadmap_service import (
    create_company_roadmap,
    get_all_company_roadmaps,
    get_company_roadmap_by_id,
    update_company_roadmap,
    delete_company_roadmap,
    update_candidate_roadmap_progress,
    get_candidate_roadmap_progress
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/company-roadmaps",
    tags=["Company Roadmaps"]
)


# --------------------------------------------------
# CREATE ROADMAP - ADMIN ONLY
# --------------------------------------------------

@router.post("/")
def create_roadmap(
    request: CompanyRoadmapCreate,
    current_user: dict = Depends(require_role("admin"))
):

    try:
        roadmap = create_company_roadmap(
            request.dict()
        )

        return {
            "message": "Company roadmap created successfully",
            "roadmap": roadmap
        }

    except Exception:
        logger.exception("Failed to create company roadmap")

        raise HTTPException(
            status_code=500,
            detail="Unable to create company roadmap"
        )


# --------------------------------------------------
# GET ALL ACTIVE ROADMAPS
# --------------------------------------------------

@router.get("/")
def list_roadmaps(
    current_user: dict = Depends(get_current_user)
):

    roadmaps = get_all_company_roadmaps()

    return {
        "total": len(roadmaps),
        "roadmaps": roadmaps
    }


# --------------------------------------------------
# GET ROADMAP BY ID
# --------------------------------------------------

@router.get("/{roadmap_id}")
def get_roadmap(
    roadmap_id: str,
    current_user: dict = Depends(get_current_user)
):

    roadmap = get_company_roadmap_by_id(
        roadmap_id
    )

    if not roadmap:
        raise HTTPException(
            status_code=404,
            detail="Company roadmap not found"
        )

    return roadmap


# --------------------------------------------------
# UPDATE ROADMAP - ADMIN ONLY
# --------------------------------------------------

@router.put("/{roadmap_id}")
def update_roadmap(
    roadmap_id: str,
    request: CompanyRoadmapUpdate,
    current_user: dict = Depends(require_role("admin"))
):

    update_data = request.dict(
        exclude_unset=True
    )

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No update fields provided"
        )

    roadmap = update_company_roadmap(
        roadmap_id,
        update_data
    )

    if not roadmap:
        raise HTTPException(
            status_code=404,
            detail="Company roadmap not found"
        )

    return {
        "message": "Company roadmap updated successfully",
        "roadmap": roadmap
    }


# --------------------------------------------------
# DELETE ROADMAP - ADMIN ONLY
# --------------------------------------------------

@router.delete("/{roadmap_id}")
def remove_roadmap(
    roadmap_id: str,
    current_user: dict = Depends(require_role("admin"))
):

    deleted = delete_company_roadmap(
        roadmap_id
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Company roadmap not found"
        )

    return {
        "message": "Company roadmap deactivated successfully"
    }


# --------------------------------------------------
# UPDATE CANDIDATE TOPIC PROGRESS
# --------------------------------------------------

@router.put("/{roadmap_id}/progress")
def update_roadmap_progress(
    roadmap_id: str,
    request: RoadmapProgressUpdate,
    current_user: dict = Depends(require_role("candidate"))
):

    progress, error = update_candidate_roadmap_progress(
        user_id=str(current_user["_id"]),
        roadmap_id=roadmap_id,
        topic_id=request.topic_id,
        status=request.status
    )

    if error:
        status_code = (
            404 if "not found" in error.lower()
            else 400
        )

        raise HTTPException(
            status_code=status_code,
            detail=error
        )

    return {
        "message": "Roadmap progress updated successfully",
        "progress": progress
    }


# --------------------------------------------------
# GET CANDIDATE ROADMAP PROGRESS
# --------------------------------------------------

@router.get("/{roadmap_id}/progress")
def get_roadmap_progress(
    roadmap_id: str,
    current_user: dict = Depends(require_role("candidate"))
):

    result = get_candidate_roadmap_progress(
        user_id=str(current_user["_id"]),
        roadmap_id=roadmap_id
    )

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Company roadmap not found"
        )

    return result
