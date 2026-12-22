from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from app.utils.security import get_current_user

from app.schemas.skill_profile import (
    SkillProfileResponse,
    SkillProfileRebuildResponse,
    SkillGapAnalysisRequest,
    SkillGapAnalysisResponse
)

from app.services.skill_profile_service import (
    analyze_skill_gap_for_target,
    build_candidate_skill_profile,
    get_candidate_skill_profile
)


router = APIRouter(
    prefix="/skill-profile",
    tags=["Candidate Skill Profile"]
)


def require_candidate(
    current_user: dict = Depends(get_current_user)
):

    if current_user.get("role") != "candidate":

        raise HTTPException(
            status_code=403,
            detail="Candidate access required."
        )

    return current_user


@router.post(
    "/rebuild",
    response_model=SkillProfileRebuildResponse
)
def rebuild_skill_profile(
    current_user: dict = Depends(require_candidate)
):

    profile = build_candidate_skill_profile(
        str(current_user["_id"])
    )

    return {
        "message": "Candidate skill profile updated successfully",
        "profile": profile
    }


@router.get(
    "/me",
    response_model=SkillProfileResponse
)
def get_my_skill_profile(
    current_user: dict = Depends(require_candidate)
):

    profile = get_candidate_skill_profile(
        str(current_user["_id"])
    )

    if not profile:

        raise HTTPException(
            status_code=404,
            detail="Skill profile not found. Rebuild it first."
        )

    return profile


@router.post(
    "/gap-analysis",
    response_model=SkillGapAnalysisResponse
)
def run_skill_gap_analysis(
    request: SkillGapAnalysisRequest,
    current_user: dict = Depends(require_candidate)
):

    return analyze_skill_gap_for_target(
        user_id=str(current_user["_id"]),
        target_role=request.target_role,
        required_skills=request.required_skills
    )