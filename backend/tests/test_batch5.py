"""Pure eligibility, ranking and schema tests — no live DB, AI or execution calls."""
from datetime import date, datetime, timezone
import unittest

from pydantic import ValidationError

from app.schemas.candidate import CandidateProfileUpdate, Education
from app.schemas.job import JobCreate, JobUpdate
from app.services.job_eligibility_service import evaluate_job_eligibility, deadline_is_open
from app.services.job_recommendation_service import rank_jobs, calculate_job_match, collect_candidate_skills


def job(**extra):
    return {
        "_id": "test-job", "title": "Java Backend Developer", "company_name": "Test",
        "status": "open", "required_skills": ["Java", "SQL", "Docker"],
        "eligible_degrees": ["B.Tech"], "eligible_branches": ["CSE"],
        "graduation_years": [2027], "minimum_cgpa": 7.5,
        "experience_min": 0, "experience_max": 2, **extra,
    }


def profile(**extra):
    return {
        "education": [{"degree": "Bachelor of Technology",
                       "field_of_study": "Computer Science & Engineering",
                       "graduation_year": 2027, "cgpa": 8.2}],
        "experience_years": 0, **extra,
    }


class EligibilityTests(unittest.TestCase):
    def test_matching_aliases_and_fresher(self):
        result = evaluate_job_eligibility(job(), profile())
        self.assertEqual(result["status"], "eligible")
        self.assertEqual(len(result["checks"]), 5)
        self.assertTrue(all(c["status"] == "met" for c in result["checks"]))

    def test_empty_profile_is_unknown(self):
        self.assertEqual(evaluate_job_eligibility(job(), {})["status"], "needs_information")

    def test_no_restrictions(self):
        self.assertEqual(evaluate_job_eligibility({"required_skills": ["Java"]}, {}),
                         {"status": "eligible", "checks": [],
                          "summary": "No specific academic or experience criteria were listed.",
                          "basis": "candidate_reported_profile"})

    def test_low_cgpa(self):
        p = profile()
        p["education"][0]["cgpa"] = 7.49
        self.assertEqual(evaluate_job_eligibility(job(), p)["status"], "not_eligible")

    def test_cgpa_boundary(self):
        p = profile()
        p["education"][0]["cgpa"] = 7.5
        self.assertEqual(evaluate_job_eligibility(job(), p)["status"], "eligible")

    def test_legacy_free_text_grade_is_not_guessed(self):
        p = profile()
        p["education"][0].pop("cgpa")
        p["education"][0]["grade"] = "90%"
        result = evaluate_job_eligibility(job(), p)
        self.assertEqual(result["status"], "needs_information")
        self.assertIsNone(next(c for c in result["checks"] if c["field"] == "cgpa")["candidate_value"])

    def test_legacy_end_year(self):
        p = profile()
        p["education"][0].pop("graduation_year")
        p["education"][0]["end_year"] = "2027"
        self.assertEqual(evaluate_job_eligibility(job(), p)["status"], "eligible")

    def test_no_cross_record_combining(self):
        p = profile(education=[
            {"degree": "B.Tech", "field_of_study": "CSE", "graduation_year": 2027, "cgpa": 6.0},
            {"degree": "M.Tech", "field_of_study": "CSE", "graduation_year": 2027, "cgpa": 9.0},
        ])
        self.assertEqual(evaluate_job_eligibility(job(), p)["status"], "not_eligible")

    def test_one_complete_matching_record_is_enough(self):
        p = profile()
        p["education"].insert(0, {"degree": "B.Sc", "cgpa": 4})
        self.assertEqual(evaluate_job_eligibility(job(), p)["status"], "eligible")

    def test_known_mismatch_with_missing_data(self):
        p = profile(education=[{"degree": "B.Sc"}])
        self.assertEqual(evaluate_job_eligibility(job(), p)["status"], "not_eligible")

    def test_experience_not_inferred_from_experience_entries(self):
        p = profile(experience_years=None, experience=[{}, {}, {}])
        self.assertEqual(evaluate_job_eligibility(job(experience_min=1), p)["status"], "needs_information")

    def test_experience_above_published_max(self):
        self.assertEqual(evaluate_job_eligibility(job(), profile(experience_years=3))["status"], "not_eligible")

    def test_age_and_name_not_used(self):
        a = evaluate_job_eligibility(job(), profile(name="A", age=20))
        b = evaluate_job_eligibility(job(), profile(name="B", age=50))
        self.assertEqual(a, b)

    def test_deadline_variants(self):
        today = date(2027, 1, 2)
        for value in [None, "2027-01-02", date(2027, 1, 3),
                      datetime(2027, 1, 2, tzinfo=timezone.utc), "2027-01-02T23:59:00Z"]:
            with self.subTest(value=value):
                self.assertTrue(deadline_is_open({"application_deadline": value}, today))
        for value in ["2027-01-01", "invalid", date(2026, 12, 31)]:
            with self.subTest(value=value):
                self.assertFalse(deadline_is_open({"application_deadline": value}, today))


class RankingTests(unittest.TestCase):
    def test_assessed_vs_unassessed(self):
        result = calculate_job_match(job(preferred_skills=["Git"]), {
            "java": {"score": 90}, "sql": {"score": None}, "git": {"score": None},
        })
        self.assertEqual(result["skill_compatibility"], 66.67)
        self.assertEqual(result["assessment_coverage"], 33.33)
        self.assertEqual(result["demonstrated_readiness"], 30.0)
        self.assertEqual(result["recommendation_score"], 52.0)
        self.assertEqual(result["unverified_skills"], ["SQL"])
        self.assertEqual(result["missing_skills"], ["Docker"])
        self.assertEqual(result["matched_preferred_skills"], ["Git"])

    def test_bad_assessment_is_not_counted(self):
        for score in [float("inf"), True, -1, 101, "80", float("nan")]:
            with self.subTest(score=score):
                result = calculate_job_match(job(), {"java": {"score": score}})
                self.assertEqual(result["assessment_coverage"], 0)

    def test_rank_order_and_filter(self):
        jobs = [
            job(_id="unmet", eligible_degrees=["MBA"]),
            job(_id="unknown", minimum_cgpa=None, experience_min=1, experience_max=None),
            job(_id="match"),
        ]
        p = profile(experience_years=None)
        jobs[2]["experience_max"] = None
        result = rank_jobs(jobs, p, {"java": {"score": 90}}, {"match": "applied"})
        self.assertEqual([r["_id"] for r in result], ["match", "unknown"])
        self.assertTrue(result[0]["already_applied"])
        self.assertEqual(result[0]["application_status"], "applied")
        self.assertEqual(result[0]["match_score"], result[0]["recommendation_score"])
        self.assertEqual(result[1]["eligibility"]["status"], "needs_information")

    def test_preferred_is_not_mandatory(self):
        p = profile()
        result = rank_jobs([job(preferred_skills=["Kubernetes"])], p, {})
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["matched_preferred_skills"], [])

    def test_minimum_score_filter(self):
        self.assertEqual(rank_jobs([job()], profile(), {}, minimum_score=1), [])

    def test_current_skills_and_valid_assessed_evidence_combined(self):
        class Collection:
            def __init__(self, one=None, rows=None):
                self.one, self.rows = one, rows or []
            def find_one(self, query):
                return self.one
            def find(self, query, projection):
                return self.rows

        db = {
            "candidate_skill_profiles": Collection({"skills": [
                {"skill_name": "Java", "score": 85}, {"skill_name": "stale", "score": None},
            ]}),
            "parsed_resumes": Collection(rows=[{"information": {"skills": ["ReactJS", "Java"]}}]),
        }
        result = collect_candidate_skills(db, "candidate", {"skills": ["SQL", "JS"]})
        self.assertEqual(set(result), {"java", "react", "sql", "javascript"})
        self.assertEqual(result["java"]["score"], 85)
        self.assertIsNone(result["sql"]["score"])


class SchemaTests(unittest.TestCase):
    def test_legacy_create_fields_still_work(self):
        request = JobCreate(title="Developer", description="Work with backend applications.",
                            required_skills=["Java"], employment_type="Full-time", location="Remote")
        self.assertEqual(request.eligible_degrees, [])
        self.assertIsNone(request.minimum_cgpa)

    def test_job_fields_validation(self):
        for data in [{"minimum_cgpa": 10.1}, {"graduation_years": [20270]},
                     {"eligible_degrees": [" "]}, {"required_skills": []}]:
            with self.subTest(data=data), self.assertRaises(ValidationError):
                JobUpdate(**data)

    def test_explicit_clear_does_not_overwrite_other_fields(self):
        self.assertEqual(JobUpdate(eligible_degrees=[], minimum_cgpa=None).model_dump(exclude_unset=True),
                         {"eligible_degrees": [], "minimum_cgpa": None})
        self.assertEqual(JobUpdate(status="closed").model_dump(exclude_unset=True), {"status": "closed"})

    def test_profile_new_fields_and_legacy_compatibility(self):
        p = CandidateProfileUpdate(education=[{"degree": "B.Tech", "institution": "College",
                     "end_year": "2027", "grade": "8.2 CGPA"}], experience_years=0)
        self.assertEqual(p.experience_years, 0)
        self.assertIsNone(p.education[0].cgpa)
        self.assertEqual(p.education[0].end_year, "2027")

    def test_education_bounds(self):
        with self.assertRaises(ValidationError):
            Education(degree="B.Tech", institution="College", cgpa=11)
        with self.assertRaises(ValidationError):
            Education(degree="B.Tech", institution="College", graduation_year=20270)


if __name__ == "__main__":
    unittest.main()
