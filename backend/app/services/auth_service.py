import bcrypt

from fastapi import HTTPException
from pymongo.errors import DuplicateKeyError

from app.config.database import get_database
from app.models.user import serialize_user

def get_user_collections():
    db = get_database()

    return db["users"]

def hash_password(password: str) -> str:
    password_bytes = password.encode("utf-8")
    if len(password_bytes) > 72:
        raise HTTPException(
            status_code=400,
            detail="Password must not exceeds 72 UTF-8 bytes"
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
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )

def register_user(user_data):
    collection = get_user_collections()
    email = str(user_data.email).strip().lower()
    existing_user = collection.find_one({
        "email": email
    })

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email is already registered"
        )
    hash_password = hash_password(
        user_data.password
    )

    user = {
        "name" : user_data.name.strip(),
        "email" : email,
        "password" : hash_password,
        "role" : "candidate"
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
    collection = get_user_collections()
    email = str(login_data.email).strip().lower()
    user = collection.find_one({
        "email": email
    })

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    password_matches = verify_password(
        login_data.password,
        user["password"]
    )

    if not password_matches:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return serialize_user(user)