
from pathlib import Path

from bson import ObjectId

from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    HTTPException
)

from fastapi.responses import FileResponse

from app.utils.security import get_current_user
from app.schemas.resume import ResumeResponse

from app.services.resume_service import (
    save_resume,
    get_user_resumes,
    get_resume_by_id,
    delete_resume
)

router = APIRouter(
    prefix="/resumes",
    tags=["Resume Management"]
)

MAX_FILE_SIZE = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".pdf": "pdf",
    ".docx": "docx"
}


def require_candidate(
    current_user: dict = Depends(get_current_user)
):

    if current_user.get("role") != "candidate":
        raise HTTPException(
            status_code=403,
            detail="Candidate access required"
        )

    return current_user


@router.post(
    "/upload",
    response_model=ResumeResponse,
    status_code=201
)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: dict = Depends(require_candidate)
):

    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are allowed"
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 5MB"
        )

    file_type = ALLOWED_EXTENSIONS[extension]

    # Validate actual file signature.
    if file_type == "pdf" and not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    if file_type == "docx" and not content.startswith(b"PK\x03\x04"):
        raise HTTPException(
            status_code=400,
            detail="Invalid DOCX file"
        )

    user_id = str(current_user["_id"])

    return save_resume(
        user_id=user_id,
        original_filename=Path(file.filename or "resume").name,
        file_type=file_type,
        file_size=len(content),
        file_content=content
    )


@router.get(
    "/my_resumes",
    response_model=list[ResumeResponse]
)
def get_my_resumes(
    current_user: dict = Depends(require_candidate)
):

    return get_user_resumes(
        str(current_user["_id"])
    )


@router.get("/{resume_id}/download")
def download_resume(
    resume_id: str,
    current_user: dict = Depends(require_candidate)
):

    if not ObjectId.is_valid(resume_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID"
        )

    resume = get_resume_by_id(
        resume_id,
        str(current_user["_id"])
    )

    file_path = Path(resume["file_path"])

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Resume file not found"
        )

    return FileResponse(
        path=file_path,
        filename=resume["original_filename"]
    )


@router.delete("/{resume_id}")
def remove_resume(
    resume_id: str,
    current_user: dict = Depends(require_candidate)
):

    if not ObjectId.is_valid(resume_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID"
        )

    return delete_resume(
        resume_id,
        str(current_user["_id"])
    )
