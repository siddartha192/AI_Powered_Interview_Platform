from bson import ObjectId
from pymongo.errors import DuplicateKeyError
from fastapi import HTTPException

from app.config.database import get_database
from app.models.candidate import serialize_candidate

def get_candidate_collection():
    db = get_database()
    return db["candidates"]

def create_candidate(candidate_data):
    collection = get_candidate_collection()
    candidate = candidate_data.model_dump()
    try:
        result = collection.insert_one(candidate)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="Candidate email already exists"
        )
    candidate["_id"] = result.inserted_id
    return serialize_candidate(candidate)

def get_all_candidates():
    collection = get_candidate_collection()
    candidates = list(collection.find())
    return[
        serialize_candidate(candidate)
        for candidate in candidates
    ]

def get_candidates_by_id(candidate_id: str):

    if not ObjectId.is_valid(candidate_id):

        raise HTTPException(
            status_code=400,
            detail="Invalid candidate ID"
        )

    collection = get_candidate_collection()

    candidate = collection.find_one({
        "_id": ObjectId(candidate_id)
    })

    if candidate is None:

        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    return serialize_candidate(candidate)

def update_candidate(candidate_id: str, candidate_data):
    collection = get_candidate_collection()
    update_data = candidate_data.model_dump(
        exclude_unset = True,
        exclude_none = True
    )


    if not update_data:
        raise HTTPException(
            status_code=400,
            detail= "No update data provided"
        )

    existing = collection.find_one(
        {
            "_id":ObjectId(candidate_id)
        }
    )
    if existing is None:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    try:
        collection.update_one(
            {"_id": ObjectId(candidate_id)},
            {"$set": update_data}
        )
    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="Candidate email already exists"
        )

    updated_candidate = collection.find_one({
        "_id" : ObjectId(candidate_id)
    })

    return serialize_candidate(updated_candidate)


def delete_candidate(candidate_id: str):
    collection = get_candidate_collection()
    result = collection.delete_one({
        "_id": ObjectId(candidate_id)
    })

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    return {
        "message": "Candidate deleted Successfully",
        "candidate_id": candidate_id
    }