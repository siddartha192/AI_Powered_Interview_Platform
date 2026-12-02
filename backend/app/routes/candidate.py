from fastapi import APIRouter

from app.schemas.candidate import (
    CandidateCreate,
    CandidateResponse,
    CandidateUpdate
)

from app.models.candidate import is_valid_obect_id
from app.services.candidate_service import (
    create_candidate,
    get_all_candidates,
    get_candidates_by_id,
    update_candidate,
    delete_candidate
)

from fastapi import HTTPException
router = APIRouter(prefix="/candidates", tags=["Candidates"])

@router.post("/", response_model=CandidateResponse, status_code=201)
def create_candidate_api(candidate: CandidateCreate):
    return create_candidate(candidate)

@router.get("/", response_model=list[CandidateResponse])
def get_all_candidate_api():
    return get_all_candidates()

@router.get("/{candidate_id}", response_model=CandidateResponse)
def get_candidate_api(candidate_id: str):
    if not is_valid_obect_id(candidate_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid candidate ID"
        )

    return get_candidates_by_id(candidate_id)

@router.put("/{candidate_id}", response_model=CandidateResponse)
def update_candidate_api(
    candidate_id : str,
    candidate: CandidateUpdate
):
    if not is_valid_obect_id(candidate_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid candidate ID"
        )

    return update_candidate(candidate_id, candidate)

@router.delete("/{candidate_id}")
def delete_candidate_api(candidate_id: str):
    if not is_valid_obect_id(candidate_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid candidate ID"
        )
    return delete_candidate(candidate_id)


