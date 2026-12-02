def serialize_user(user):
    if user is None:
        return None

    user["_id"] = str(user["_id"])
    user.pop("password", None)
    return user
