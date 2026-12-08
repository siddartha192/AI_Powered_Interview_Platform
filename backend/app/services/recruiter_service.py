
from pathlib import Path
from datetime import datetime, timezone

from bson import ObjectId
from fastapi import HTTPException

from app.config.database import get_database
from app.models.resume import serialize_resume


BASE_DIR = Path(__file__).resolve().parents[2]

UPLOAD_DIR = BASE_DIR / "uploads" / "resumes"

UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)


def get_resume_collection():

    db = get_database()

    return db["resumes"]


def save_resume(
    user_id: str,
    original_filename: str,
    file_type: str,
    file_size: int,
    file_content: bytes
):

    collection = get_resume_collection()

    resume_id = ObjectId()

    safe_filename = f"{resume_id}.{file_type}"

    file_path = UPLOAD_DIR / safe_filename

    resume = {
        "_id": resume_id,
        "user_id": user_id,
        "filename": safe_filename,
        "original_filename": original_filename,
        "file_path": str(file_path),
        "file_type": file_type,
        "file_size": file_size,
        "uploaded_at": datetime.now(timezone.utc)
    }

    try:

        with open(file_path, "wb") as file:
            file.write(file_content)

        collection.insert_one(resume)

        return serialize_resume(resume)

    except Exception:

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Unable to save resume"
        )


def get_user_resumes(user_id: str):

    collection = get_resume_collection()

    resumes = collection.find({
        "user_id": user_id
    }).sort("uploaded_at", -1)

    return [
        serialize_resume(resume)
        for resume in resumes
    ]


def get_resume_by_id(
    resume_id: str,
    user_id: str
):

    if not ObjectId.is_valid(resume_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID"
        )

    collection = get_resume_collection()

    resume = collection.find_one({
        "_id": ObjectId(resume_id),
        "user_id": user_id
    })

    if resume is None:
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )

    return resume


def delete_resume(
    resume_id: str,
    user_id: str
):

    collection = get_resume_collection()

    resume = get_resume_by_id(
        resume_id,
        user_id
    )

    file_path = Path(resume["file_path"])

    # Delete the database record first.
    result = collection.delete_one({
        "_id": ObjectId(resume_id),
        "user_id": user_id
    })

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Resume not found"
        )

    # Remove the stored file after database deletion.
    try:

        if file_path.is_file():
            file_path.unlink()

    except OSError:
        # Database deletion succeeded; report file cleanup separately.
        raise HTTPException(
            status_code=500,
            detail="Resume record deleted, but stored file cleanup failed"
        )

    return {
        "message": "Resume deleted successfully",
        "resume_id": resume_id
    }


def get_all_user_resumes(user_id: str):

    collection = get_resume_collection()

    return [
        serialize_resume(resume)
        for resume in collection.find({
            "user_id": user_id
        })
    ]
