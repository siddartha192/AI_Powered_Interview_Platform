
import bcrypt

from datetime import datetime, timezone

from fastapi import HTTPException
from pymongo.errors import DuplicateKeyError

from app.config.database import get_database
from app.models.user import serialize_user


def get_user_collection():
    return get_database()["users"]


def hash_password(password: str) -> str:
    password_bytes = password.encode("utf-8")

    if len(password_bytes) > 72:
        raise HTTPException(
            status_code=400,
            detail="Password must not exceed 72 UTF-8 bytes"
        )

    hashed = bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt(rounds=12)
    )

    return hashed.decode("utf-8")


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:

    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8")
        )
    except (ValueError, TypeError):
        return False


def register_user(user_data):
    role = getattr(user_data, "role", "candidate")
    if role not in ("candidate", "recruiter"):
        raise HTTPException(status_code=403, detail="Public registration cannot create administrators")
    if not user_data.name.strip():
        raise HTTPException(status_code=400, detail="Name is required")
    collection = get_user_collection()

    email = str(user_data.email).strip().lower()

    # Check whether email is already registered.
    existing_user = collection.find_one({
        "email": email
    })

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email is already registered"
        )

    # Hash the password.
    hashed_password = hash_password(user_data.password)

    # Public registration can create candidates or unverified recruiters only.
    # Recruiter permissions require a separately verified company profile.
    user = {
        "name": user_data.name.strip(),
        "email": email,
        "password": hashed_password,
        "role": role,
        "is_active": True,
        "created_at": datetime.now(timezone.utc)
    }

    try:
        result = collection.insert_one(user)

    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="Email is already registered"
        )

    user["_id"] = result.inserted_id

    return serialize_user(user)


def login_user(login_data):
    collection = get_user_collection()

    email = str(login_data.email).strip().lower()

    user = collection.find_one({
        "email": email
    })

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    stored_password = user.get("password")

    if not stored_password or not verify_password(
        login_data.password,
        stored_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not user.get("is_active", True):
        raise HTTPException(
            status_code=403,
            detail="Your account has been deactivated"
        )

    return serialize_user(user)
