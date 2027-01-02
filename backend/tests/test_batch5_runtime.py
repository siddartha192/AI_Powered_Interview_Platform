"""Service/authorization regression tests with real imports and mocked DB (no network)."""
import os
import unittest
from unittest.mock import MagicMock, patch
import importlib.util

missing = [name for name in ("pymongo", "bcrypt", "email_validator", "jwt", "dotenv")
           if not importlib.util.find_spec(name)]
if missing:
    raise unittest.SkipTest("Install backend requirements: " + ", ".join(missing))

os.environ.setdefault("JWT_SECRET_KEY", "local-only-test-key-never-use-in-production")

from fastapi import HTTPException
from pydantic import ValidationError
from bson import ObjectId
from app.schemas.user import UserRegister
from app.services import auth_service
from app.utils import security
from app.services import job_service


class RegistrationTests(unittest.TestCase):
    def test_candidate_default_and_recruiter_allowed(self):
        for expected, extras in [("candidate", {}), ("recruiter", {"role": "recruiter"})]:
            with self.subTest(role=expected):
                model = UserRegister(name="Test Account", email="account@gmail.com",
                                     password="local-test-password", **extras)
                users = MagicMock()
                users.find_one.return_value = None
                inserted = {}
                def insert(doc):
                    inserted.update(doc)
                    return MagicMock(inserted_id=ObjectId())
                users.insert_one.side_effect = insert
                with patch.object(auth_service, "get_user_collection", return_value=users), \
                     patch.object(auth_service, "hash_password", return_value="hash"):
                    result = auth_service.register_user(model)
                self.assertEqual(inserted["role"], expected)
                self.assertEqual(inserted["password"], "hash")
                self.assertEqual(result["role"], expected)
                self.assertNotIn("password", result)
                self.assertNotIn("verification_status", inserted)

    def test_admin_public_registration_schema_rejected(self):
        with self.assertRaises(ValidationError):
            UserRegister(name="Test", email="account@gmail.com", password="somepassword", role="admin")

    def test_service_defense_in_depth(self):
        from types import SimpleNamespace
        with patch.object(auth_service, "get_user_collection") as collection:
            with self.assertRaises(HTTPException) as e:
                auth_service.register_user(SimpleNamespace(role="admin", name="Test"))
            self.assertEqual(e.exception.status_code, 403)
            collection.assert_not_called()

    def test_pending_or_rejected_recruiters_denied(self):
        for state in ("pending", "rejected", None, "verified"):
            with self.subTest(state=state):
                db = {"recruiter_profiles": MagicMock()}
                db["recruiter_profiles"].find_one.return_value = (
                    {"verification_status": state} if state else None
                )
                recruiter = {"_id": ObjectId(), "role": "recruiter", "is_active": True}
                with patch.object(security.database_module, "get_database", return_value=db):
                    if state == "verified":
                        self.assertEqual(security.require_verified_recruiter(recruiter), recruiter)
                    else:
                        with self.assertRaises(HTTPException) as e:
                            security.require_verified_recruiter(recruiter)
                        self.assertEqual(e.exception.status_code, 403)

    def test_candidate_cannot_use_recruiter_guard(self):
        with self.assertRaises(HTTPException) as e:
            security.require_verified_recruiter({"role": "candidate"})
        self.assertEqual(e.exception.status_code, 403)


class JobAvailabilityTests(unittest.TestCase):
    def test_expired_or_closed_job_rejected_without_database(self):
        self.assertFalse(job_service.job_is_available({"status": "closed"}))
        self.assertFalse(job_service.job_is_available({"status": "open", "application_deadline": "2000-01-01"}))

    def test_verified_active_owner_required(self):
        rid = str(ObjectId())
        db = {"users": MagicMock(), "recruiter_profiles": MagicMock()}
        db["users"].find.return_value = [{"_id": ObjectId(rid)}]
        db["recruiter_profiles"].find.return_value = [{"user_id": rid}]
        self.assertTrue(job_service.job_is_available({"status": "open", "recruiter_id": rid}, db))
        db["recruiter_profiles"].find.return_value = []
        self.assertFalse(job_service.job_is_available({"status": "open", "recruiter_id": rid}, db))

if __name__ == "__main__":
    unittest.main()
