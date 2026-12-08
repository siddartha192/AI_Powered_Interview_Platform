from datetime import datetime, timezone

from fastapi import HTTPException
from pymongo.errors import DuplicateKeyError

from app.config.database import get_database
from app.services.auth_service import hash_password


def create_recruiter_account(recruiter_data: dict):

    db = get_database()
    users = db["users"]

    name = recruiter_data["name"].strip()
    email = recruiter_data["email"].strip().lower()
    password = recruiter_data["password"]

    if "@" not in email:
        raise HTTPException(
            status_code=400,
            detail="Invalid email address"
        )

    existing_user = users.find_one({"email": email})

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists"
        )

    recruiter = {
        "name": name,
        "email": email,
        "password": hash_password(password),
        "role": "recruiter",
        "is_active": True,
        "created_at": datetime.now(timezone.utc)
    }

    try:
        result = users.insert_one(recruiter)

    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists"
        )

    return {
        "id": str(result.inserted_id),
        "name": name,
        "email": email,
        "role": "recruiter",
        "is_active": True
    }