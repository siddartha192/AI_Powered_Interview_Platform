from pathlib import Path
from bson import ObjectId

from fastapi import APIRouter, Depends, HTTPException

from app.utils.security import get_current_user

from app.services.resume_service import get_resume_by_id

from app.services.resume_parser_service import parse_resume

from app.services.resume_information_service import (
    extract_resume_information
)

from app.services.parsed_resume_service import (
    save_parsed_resume,
    get_parsed_resume
)


router = APIRouter(
    prefix="/resume-parser",
    tags=["Resume Parsing"]
)


@router.post("/{resume_id}/parse")
def parse_uploaded_resume(
    resume_id: str,
    current_user: dict = Depends(get_current_user)
):

    if not ObjectId.is_valid(resume_id):

        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID"
        )

    user_id = str(current_user["_id"])

    resume = get_resume_by_id(
        resume_id,
        user_id
    )

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Resume not found or you do not have access to it"
    )

    file_path = Path(resume["file_path"])

    if not file_path.is_file():

        raise HTTPException(
            status_code=404,
            detail="Resume file not found"
        )

    try:

        extracted_data = parse_resume(
            str(file_path)
        )

        information = extract_resume_information(
            extracted_data["cleaned_text"]
        )

        saved_data = save_parsed_resume(
            user_id=user_id,
            resume_id=resume_id,
            extracted_text=extracted_data["cleaned_text"],
            information=information
        )

        return {
            "message": "Resume parsed and saved successfully",
            "parsed_resume": saved_data
        }

    except HTTPException:
        raise

    except Exception:

        raise HTTPException(
            status_code=400,
            detail="Unable to parse this resume"
        )


@router.get("/{resume_id}/parsed")
def get_saved_parsed_resume(
    resume_id: str,
    current_user: dict = Depends(get_current_user)
):

    if not ObjectId.is_valid(resume_id):

        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID"
        )

    user_id = str(current_user["_id"])

    return get_parsed_resume(
        resume_id,
        user_id
    )