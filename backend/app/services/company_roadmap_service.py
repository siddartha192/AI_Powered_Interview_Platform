
import re
from datetime import datetime, timezone

from bson import ObjectId

from app.config.database import get_database


# --------------------------------------------------
# DATABASE COLLECTIONS
# --------------------------------------------------

def get_roadmap_collection():
    return get_database()["company_roadmaps"]


def get_progress_collection():
    return get_database()["candidate_roadmap_progress"]


# --------------------------------------------------
# SERIALIZATION HELPERS
# --------------------------------------------------

def serialize_roadmap(roadmap):
    if not roadmap:
        return None

    roadmap["id"] = str(roadmap.pop("_id"))

    return roadmap


def prepare_phases(phases):
    prepared_phases = []

    for phase in phases:
        phase_data = dict(phase)

        phase_data["phase_id"] = str(ObjectId())

        prepared_topics = []

        for topic in phase_data.get("topics", []):
            topic_data = dict(topic)

            topic_data["topic_id"] = str(ObjectId())

            prepared_topics.append(topic_data)

        phase_data["topics"] = prepared_topics

        prepared_phases.append(phase_data)

    return prepared_phases


# --------------------------------------------------
# CREATE ROADMAP
# --------------------------------------------------

def create_company_roadmap(roadmap_data: dict):

    collection = get_roadmap_collection()

    now = datetime.now(timezone.utc)

    roadmap = dict(roadmap_data)

    roadmap["phases"] = prepare_phases(
        roadmap.get("phases", [])
    )

    roadmap["company_name"] = roadmap["company_name"].strip()
    roadmap["role_title"] = roadmap["role_title"].strip()

    roadmap["created_at"] = now
    roadmap["updated_at"] = now

    roadmap["is_active"] = True

    result = collection.insert_one(roadmap)

    saved_roadmap = collection.find_one({
        "_id": result.inserted_id
    })

    return serialize_roadmap(saved_roadmap)


# --------------------------------------------------
# GET ALL ROADMAPS
# --------------------------------------------------

def get_all_company_roadmaps():

    roadmaps = get_roadmap_collection().find({
        "is_active": True
    }).sort("created_at", -1)

    return [
        serialize_roadmap(roadmap)
        for roadmap in roadmaps
    ]


# --------------------------------------------------
# GET ROADMAP BY ID
# --------------------------------------------------

def find_existing_company_roadmap(
    company_name: str,
    role_title: str,
    experience_level: str | None = None
):
    query = {
        "is_active": True,
        "company_name": {
            "$regex": f"^{re.escape(company_name.strip())}$",
            "$options": "i"
        },
        "role_title": {
            "$regex": f"^{re.escape(role_title.strip())}$",
            "$options": "i"
        }
    }

    if experience_level:
        query["$or"] = [
            {"experience_level": experience_level},
            {"experience_level": {"$exists": False}}
        ]

    roadmap = get_roadmap_collection().find_one(
        query,
        sort=[("created_at", -1)]
    )

    return serialize_roadmap(roadmap)


def get_company_roadmap_by_id(roadmap_id: str):

    if not ObjectId.is_valid(roadmap_id):
        return None

    roadmap = get_roadmap_collection().find_one({
        "_id": ObjectId(roadmap_id),
        "is_active": True
    })

    return serialize_roadmap(roadmap)


# --------------------------------------------------
# UPDATE ROADMAP
# --------------------------------------------------

def update_company_roadmap(
    roadmap_id: str,
    update_data: dict
):

    if not ObjectId.is_valid(roadmap_id):
        return None

    collection = get_roadmap_collection()

    existing = collection.find_one({
        "_id": ObjectId(roadmap_id),
        "is_active": True
    })

    if not existing:
        return None

    updates = dict(update_data)

    if "phases" in updates:
        updates["phases"] = prepare_phases(
            updates["phases"]
        )

    if "company_name" in updates:
        updates["company_name"] = updates["company_name"].strip()

    if "role_title" in updates:
        updates["role_title"] = updates["role_title"].strip()

    updates["updated_at"] = datetime.now(timezone.utc)

    collection.update_one(
        {"_id": ObjectId(roadmap_id)},
        {"$set": updates}
    )

    updated = collection.find_one({
        "_id": ObjectId(roadmap_id)
    })

    return serialize_roadmap(updated)


# --------------------------------------------------
# DELETE ROADMAP (SOFT DELETE)
# --------------------------------------------------

def delete_company_roadmap(roadmap_id: str):

    if not ObjectId.is_valid(roadmap_id):
        return False

    result = get_roadmap_collection().update_one(
        {
            "_id": ObjectId(roadmap_id),
            "is_active": True
        },
        {
            "$set": {
                "is_active": False,
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    return result.modified_count > 0


# --------------------------------------------------
# FIND TOPIC IN ROADMAP
# --------------------------------------------------

def topic_exists(roadmap: dict, topic_id: str):

    for phase in roadmap.get("phases", []):

        for topic in phase.get("topics", []):

            if topic.get("topic_id") == topic_id:
                return True

    return False


# --------------------------------------------------
# UPDATE CANDIDATE TOPIC PROGRESS
# --------------------------------------------------

def update_candidate_roadmap_progress(
    user_id: str,
    roadmap_id: str,
    topic_id: str,
    status: str
):

    roadmap = get_company_roadmap_by_id(roadmap_id)

    if not roadmap:
        return None, "Roadmap not found"

    if not topic_exists(roadmap, topic_id):
        return None, "Topic not found in this roadmap"

    now = datetime.now(timezone.utc)

    progress_collection = get_progress_collection()

    progress_collection.update_one(
        {
            "user_id": str(user_id),
            "roadmap_id": roadmap_id,
            "topic_id": topic_id
        },
        {
            "$set": {
                "status": status,
                "updated_at": now
            },
            "$setOnInsert": {
                "user_id": str(user_id),
                "roadmap_id": roadmap_id,
                "topic_id": topic_id,
                "created_at": now
            }
        },
        upsert=True
    )

    progress = progress_collection.find_one({
        "user_id": str(user_id),
        "roadmap_id": roadmap_id,
        "topic_id": topic_id
    })

    progress["id"] = str(progress.pop("_id"))

    return progress, None


# --------------------------------------------------
# GET CANDIDATE ROADMAP PROGRESS
# --------------------------------------------------

def get_candidate_roadmap_progress(
    user_id: str,
    roadmap_id: str
):

    roadmap = get_company_roadmap_by_id(roadmap_id)

    if not roadmap:
        return None

    progress_records = list(
        get_progress_collection().find({
            "user_id": str(user_id),
            "roadmap_id": roadmap_id
        })
    )

    progress_by_topic = {
        item["topic_id"]: item["status"]
        for item in progress_records
    }

    total_topics = 0
    completed_topics = 0

    phases = []

    for phase in roadmap.get("phases", []):

        phase_data = dict(phase)
        topics = []

        for topic in phase.get("topics", []):

            topic_data = dict(topic)

            topic_id = topic["topic_id"]

            status = progress_by_topic.get(
                topic_id,
                "not_started"
            )

            topic_data["status"] = status

            total_topics += 1

            if status == "completed":
                completed_topics += 1

            topics.append(topic_data)

        phase_data["topics"] = topics
        phases.append(phase_data)

    completion_percentage = (
        round(
            completed_topics / total_topics * 100,
            2
        )
        if total_topics else 0
    )

    return {
        "roadmap": roadmap,
        "phases": phases,
        "total_topics": total_topics,
        "completed_topics": completed_topics,
        "completion_percentage": completion_percentage
    }
