
def serialize_resume(resume):
    return {
        "_id": str(resume["_id"]),
        "user_id": str(resume["user_id"]),
        "filename": resume["filename"],
        "original_filename": resume["original_filename"],
        "file_type": resume["file_type"],
        "file_size": resume["file_size"],
        "uploaded_at": resume["uploaded_at"]
    }
