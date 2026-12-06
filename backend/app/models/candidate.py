
from bson import ObjectId


def serialize_candidate(candidate):

    if candidate is None:
        return None

    candidate["_id"] = str(candidate["_id"])

    return candidate


def is_valid_object_id(candidate_id: str) -> bool:

    return ObjectId.is_valid(candidate_id)
