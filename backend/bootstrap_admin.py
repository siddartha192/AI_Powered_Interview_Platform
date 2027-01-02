"""Create CareerPilot's first administrator from a trusted local terminal.

Place this file at backend/bootstrap_admin.py and run:
    python bootstrap_admin.py

Uses the app's existing MongoDB configuration and bcrypt password helper.
Never register an administrator through the public registration endpoint.
Only run once at a time, from a trusted developer workstation.
"""
from datetime import datetime, timezone
from getpass import getpass, GetPassWarning
import warnings


def validate_account(name, email, password):
    """Validate user input using the project's existing dependencies."""
    from email_validator import validate_email, EmailNotValidError

    name = name.strip()
    if not 2 <= len(name) <= 100:
        raise ValueError("Name must be between 2 and 100 characters.")
    try:
        email = validate_email(
            email.strip(), check_deliverability=False
        ).normalized.lower()
    except EmailNotValidError:
        raise ValueError("Enter a valid email address.") from None
    if not 12 <= len(password) or len(password.encode("utf-8")) > 72:
        raise ValueError(
            "Use at least 12 characters and no more than 72 UTF-8 bytes."
        )
    return name, email


def provision_first_admin(users, name, email, password, hash_password):
    """Create a fresh account only; never elevate or overwrite an existing user."""
    from pymongo.errors import DuplicateKeyError

    existing = users.find_one({"email": email}, {"role": 1})
    if existing:
        if existing.get("role") == "admin":
            return "already_exists"
        raise ValueError(
            "This email is already registered. Use a new administrator email. "
            "Existing accounts are never promoted by this script."
        )
    if users.find_one({"role": "admin"}, {"_id": 1}):
        raise ValueError(
            "An administrator already exists. This script is only for "
            "initial administrator provisioning."
        )

    document = {
        "name": name,
        "email": email,
        "password": hash_password(password),
        "role": "admin",
        "is_active": True,
        "created_at": datetime.now(timezone.utc),
    }
    try:
        users.insert_one(document)
    except DuplicateKeyError:
        raise ValueError(
            "Account already exists. No user account was overwritten."
        ) from None
    return "created"


def main():
    print("CareerPilot — initial administrator provisioning")
    print("This creates one privileged account in the configured MongoDB database.")
    print("Choose a dedicated administrator email, not a candidate email.")
    try:
        name = input("Administrator name: ")
        email = input("Administrator email: ")
        with warnings.catch_warnings():
            # Do not fall back to echoing the password in an unsupported terminal.
            warnings.simplefilter("error", GetPassWarning)
            password = getpass("Administrator password (hidden): ")
            confirmation = getpass("Repeat password (hidden): ")
        if password != confirmation:
            raise ValueError("Passwords do not match.")
        del confirmation
        name, email = validate_account(name, email, password)
        if input('Type CREATE ADMIN to confirm: ').strip() != "CREATE ADMIN":
            print("Cancelled. No database changes made.")
            return 1
    except (KeyboardInterrupt, EOFError, GetPassWarning):
        print("\nCancelled. Use a terminal supporting hidden password input.")
        return 1
    except ValueError as err:
        print(f"Cannot create administrator: {err}")
        return 1

    from app.config.database import (
        connect_to_mongodb,
        get_database,
        close_mongodb_connection,
    )
    from app.services.auth_service import hash_password

    try:
        connect_to_mongodb()
        outcome = provision_first_admin(
            get_database()["users"], name, email, password, hash_password
        )
        if outcome == "already_exists":
            print("Administrator already exists. No changes made.")
        else:
            print("Administrator account created successfully.")
        print("Use the existing CareerPilot login to sign in.")
        return 0
    except ValueError as err:
        print(f"Cannot create administrator: {err}")
        return 1
    except Exception:
        print("Administrator provisioning failed. Check the local database connection and configuration.")
        return 1
    finally:
        del password
        close_mongodb_connection()


if __name__ == "__main__":
    raise SystemExit(main())
