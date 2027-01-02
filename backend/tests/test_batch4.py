"""Run from backend with: python -m unittest discover -s tests -p test_batch4.py"""
import unittest
from unittest.mock import MagicMock, patch
from pydantic import ValidationError

from app.schemas.preparation_plan import PreparationPlanRequest, PreparationPlanResponse
from app.services import preparation_plan_service as plans
from app.services import interview_personalization_service as context
from app.services import ai_question_service as questions
from app.schemas.interview import InterviewSessionRequest
from app.services import interview_session_service as sessions
from app.services import skill_profile_service as skills


def sample_gap():
    return {
        "target_role": "Backend Developer",
        "readiness_score": 42.5,
        "skill_coverage_percentage": 75,
        "assessment_coverage_percentage": 50,
        "skill_breakdown": [
            {"skill": "Java", "status": "strong", "score": 90},
            {"skill": "SQL", "status": "needs_improvement", "score": 50},
            {"skill": "Docker", "status": "unverified", "score": None},
            {"skill": "Spring Boot", "status": "missing", "score": None},
        ],
    }


class PreparationPlanTests(unittest.TestCase):
    @patch.object(plans, "analyze_skill_gap_for_target", return_value=sample_gap())
    def test_schedule_priority_and_time_budget(self, analyze):
        req = PreparationPlanRequest(
            target_role=" Backend Developer ",
            required_skills=["Java", "SQL", "Docker", "Spring Boot"],
            days=7, minutes_per_day=47,
        )
        result = PreparationPlanResponse.model_validate(plans.build_preparation_plan("candidate", req))
        self.assertEqual(result.days, len(result.schedule))
        self.assertEqual(result.total_minutes, 329)
        self.assertEqual([day.skill for day in result.schedule[:4]], ["Spring Boot", "SQL", "Docker", "Java"])
        for day in result.schedule:
            self.assertEqual(sum(task.minutes for task in day.tasks), 47)
        self.assertEqual(result.unscheduled_skills, [])
        self.assertGreater(sum(day.skill == "Spring Boot" for day in result.schedule), 1)
        analyze.assert_called_once_with(user_id="candidate", target_role="Backend Developer", required_skills=req.required_skills)

    @patch.object(plans, "analyze_skill_gap_for_target", return_value=sample_gap())
    def test_short_plan_discloses_unscheduled_skills(self, _):
        req = PreparationPlanRequest(target_role="Backend Developer", required_skills=["Java", "SQL", "Docker", "Spring Boot"], days=2)
        result = plans.build_preparation_plan("candidate", req)
        self.assertEqual(result["unscheduled_skills"], ["Docker", "Java"])

    def test_bad_input(self):
        for kwargs in [{"days": 0}, {"minutes_per_day": 181}, {"required_skills": ["  "]}, {"target_role": "   "}]:
            data = {"target_role": "Developer", "required_skills": ["Java"]}
            data.update(kwargs)
            with self.subTest(kwargs=kwargs), self.assertRaises(ValidationError):
                PreparationPlanRequest(**data)
    
    @patch.object(plans, "analyze_skill_gap_for_target", return_value={**sample_gap(), "skill_breakdown": []})
    def test_empty_normalized_skills(self, _):
        req = PreparationPlanRequest(target_role="Developer", required_skills=["Java"])
        with self.assertRaises(ValueError):
            plans.build_preparation_plan("candidate", req)


class InterviewPersonalizationTests(unittest.TestCase):
    def setUp(self):
        collection = MagicMock()
        collection.find.return_value.sort.return_value.limit.return_value = [
            {"questions": [{"question": "Explain SQL joins."}, {"question": " explain SQL joins. "}]}
        ]
        db_patch = patch.object(context, "get_database", return_value={"interview_sessions": collection})
        db_patch.start()
        self.addCleanup(db_patch.stop)
        self.collection = collection

    @patch.object(context, "build_candidate_skill_profile", return_value={"skills": [
        {"skill_name": "SQL", "score": 50}, {"skill_name": "Java", "score": 90},
        {"skill_name": "Docker", "score": None},
    ]})
    def test_evidence_and_history(self, _):
        result = context.build_interview_context("owner", "Backend Developer", ["Java", "SQL", "Docker"], "technical", "hard")
        self.assertEqual(result["difficulty"], "easy")
        self.assertEqual(result["priority_skills"], ["SQL", "Docker"])
        self.assertEqual(result["recent_questions"], ["Explain SQL joins."])
        query = self.collection.find.call_args.args[0]
        self.assertEqual(query["user_id"], "owner")
        self.assertEqual(query["status"], "completed")

    @patch.object(context, "build_candidate_skill_profile", return_value={"skills": []})
    def test_no_assessments_preserve_manual_difficulty(self, _):
        result = context.build_interview_context("owner", "Developer", ["Java"], "technical", "medium")
        self.assertEqual(result["difficulty"], "medium")
        self.assertEqual(result["priority_skills"], ["Java"])

    @patch.object(context, "build_candidate_skill_profile", return_value={"skills": [{"skill_name": "Java", "score": 91}]})
    def test_difficulty_increases_for_strong_assessed_skills(self, _):
        result = context.build_interview_context("owner", "Developer", ["Java"], "technical", "easy")
        self.assertEqual(result["difficulty"], "hard")

    @patch.object(context, "build_candidate_skill_profile")
    def test_hr_does_not_use_technical_scores(self, build):
        result = context.build_interview_context("owner", "Developer", ["Java"], "hr", "hard")
        self.assertEqual(result["difficulty"], "hard")
        self.assertEqual(result["priority_skills"], [])
        build.assert_not_called()


class QuestionValidationTests(unittest.TestCase):
    @patch.object(questions, "generate_ai_json")
    def test_duplicate_history_rejected(self, ai):
        ai.return_value = {"questions": [{
            "question": " Explain SQL joins. ", "skill": "SQL", "expected_topics": ["join"]
        }]}
        result = questions.generate_dynamic_questions("Developer", ["SQL"], "technical", "easy", 1,
                                                    recent_questions=["explain sql joins."])
        self.assertIsNone(result)

    @patch.object(questions, "generate_ai_json")
    def test_duplicate_within_session_rejected(self, ai):
        item = {"question": "Explain indexes.", "skill": "SQL", "expected_topics": ["index"]}
        ai.return_value = {"questions": [item, item]}
        self.assertIsNone(questions.generate_dynamic_questions("Developer", ["SQL"], "technical", "easy", 2))

    @patch.object(questions, "generate_ai_json")
    def test_valid_question_and_old_signature(self, ai):
        ai.return_value = {"questions": [{
            "question": "How would you choose an index?", "skill": "SQL", "expected_topics": ["index"]
        }]}
        result = questions.generate_dynamic_questions("Developer", ["SQL"], "technical", "easy", 1)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["difficulty"], "easy")


class SessionIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.collection = MagicMock()
        self.collection.insert_one.return_value.inserted_id = "new-session"
        db = patch.object(sessions, "get_session_collection", return_value=self.collection)
        db.start()
        self.addCleanup(db.stop)
        self.user = {"_id": "candidate-1"}
        self.context = {
            "enabled": True,
            "requested_difficulty": "medium",
            "difficulty": "easy",
            "priority_skills": ["SQL"],
            "recent_questions": ["Old question"],
            "historical_questions_considered": 1,
            "assessed_skill_count": 1,
        }

    @patch.object(sessions, "generate_dynamic_questions", return_value=[{"question": "A new question"}])
    @patch.object(sessions, "build_interview_context")
    def test_manual_mode_is_default(self, build, generate):
        request = InterviewSessionRequest(job_title="Backend Developer", skills=["Java"])
        result = sessions.create_interview_session(self.user, request)
        build.assert_not_called()
        self.assertEqual(result["difficulty"], "medium")
        self.assertEqual(result["question_source"], "ai")
        self.assertNotIn("personalization", result)
        self.assertIsNone(generate.call_args.kwargs["recent_questions"])
        self.collection.insert_one.assert_called_once()

    @patch.object(sessions, "get_parsed_resume_skills", return_value=["SQL", "Java"])
    @patch.object(sessions, "build_interview_context")
    @patch.object(sessions, "generate_dynamic_questions", return_value=[{"question": "A new question"}])
    def test_personalized_session_passes_context_and_saves_metadata(self, generate, build, resume):
        build.return_value = self.context
        request = InterviewSessionRequest(
            job_title="Backend Developer", skills=["Java"], resume_id="selected-resume",
            personalize=True, difficulty="medium", number_of_questions=1,
        )
        result = sessions.create_interview_session(self.user, request)
        resume.assert_called_once_with("selected-resume", "candidate-1")
        self.assertEqual(build.call_args.kwargs["skills"], ["Java", "SQL"])
        self.assertEqual(build.call_args.kwargs["user_id"], "candidate-1")
        self.assertEqual(generate.call_args.kwargs["difficulty"], "easy")
        self.assertEqual(generate.call_args.kwargs["priority_skills"], ["SQL"])
        self.assertEqual(generate.call_args.kwargs["recent_questions"], ["Old question"])
        self.assertEqual(result["difficulty"], "easy")
        self.assertEqual(result["questions"][0]["difficulty"], "easy")
        self.assertEqual(result["question_source"], "ai")
        self.assertEqual(result["personalization"]["requested_difficulty"], "medium")
        self.assertNotIn("recent_questions", result["personalization"])
        self.assertEqual(request.difficulty, "medium")
        self.collection.insert_one.assert_called_once()

    @patch.object(sessions, "build_interview_context")
    @patch.object(sessions, "generate_dynamic_questions", return_value=None)
    @patch.object(sessions, "generate_questions", return_value=[{"question": "Bank question"}])
    def test_fallback_respects_selected_difficulty(self, fallback, generate, build):
        build.return_value = self.context
        request = InterviewSessionRequest(job_title="Backend Developer", skills=["SQL"], personalize=True)
        result = sessions.create_interview_session(self.user, request)
        self.assertEqual(fallback.call_args.kwargs["difficulty"], "easy")
        self.assertEqual(result["question_source"], "question_bank")
        self.assertEqual(result["difficulty"], "easy")
        self.assertTrue(result["personalization"]["enabled"])

    @patch.object(sessions, "generate_dynamic_questions", return_value=None)
    @patch.object(sessions, "generate_questions", return_value=[])
    def test_no_questions_does_not_create_session(self, fallback, generate):
        request = InterviewSessionRequest(job_title="Backend Developer", skills=["SQL"])
        with self.assertRaises(ValueError):
            sessions.create_interview_session(self.user, request)
        self.collection.insert_one.assert_not_called()


class ScoreValidationTests(unittest.TestCase):
    def test_only_finite_bounded_numeric_scores(self):
        for value in (0, 50.5, 100):
            self.assertTrue(skills._valid_assessment_score(value))
        for value in (None, True, "90", -1, 101, float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                self.assertFalse(skills._valid_assessment_score(value))


if __name__ == "__main__":
    unittest.main()
