import os
import jwt

from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from typing import Callable

from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from bson import ObjectId

import app.config.database as database_module

load_dotenv()
SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", 30))

if not SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY is missing from .env")

bearer_schema = HTTPBearer()


def validate_object_id(record_id: str) -> ObjectId:
    """D. Validate and convert a string into a MongoDB ObjectId."""
    if not record_id or not ObjectId.is_valid(record_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid ID"
        )
    return ObjectId(record_id)


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    current_time = datetime.now(timezone.utc)
    expire_time = current_time + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({
        "iat": current_time,
        "exp": expire_time
    })

    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_schema)) -> dict:
    token = credentials.credentials
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )
        user_id = payload.get("sub")

        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token",
                headers={"WWW-Authenticate": "Bearer"}
            )

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token has expired",
            headers={"WWW-Authenticate": "Bearer"}
        )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # D. Validate ObjectId before querying
    if not ObjectId.is_valid(user_id):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user identifier"
        )

    # C. Safe runtime database reference
    users_collection = database_module.database["users"]
    user = users_collection.find_one({"_id": ObjectId(user_id)})

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account no longer exists"
        )

    # A. Check active accounts in authentication
    if not user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account has been deactivated"
        )

    user.pop("password", None)
    user["_id"] = str(user["_id"])

    return user


def require_role(required_role: str) -> Callable:
    def role_checker(current_user: dict = Depends(get_current_user)) -> dict:
        if current_user.get("role") != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource"
            )
        return current_user
    return role_checker


def require_verified_recruiter(current_user: dict = Depends(get_current_user)) -> dict:
    """B. Ensure recruiters have the recruiter role and are verified."""
    if current_user.get("role") != "recruiter":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Recruiter access required"
        )

    # C. Safe runtime database reference
    profile = database_module.database["recruiter_profiles"].find_one({
        "user_id": str(current_user["_id"])
    })

    if not profile or profile.get("verification_status") != "verified":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Recruiter verification required"
        )

    return current_user


def verify_candidate_ownership(target_user_id: str, current_user: dict) -> None:
    """E. Ensure candidates can only access their own data unless an admin/verified recruiter."""
    if current_user.get("role") == "admin":
        return

    if current_user.get("role") == "candidate" and str(current_user["_id"]) != str(target_user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access another candidate's information"
        )