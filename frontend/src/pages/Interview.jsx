import { useEffect, useState } from "react";
import { useLocation } from "react-router-dom";
import api from "../api/axios";
import "./Interview.css";

const initialConfig = {
  job_title: "Java Developer",
  interview_type: "technical",
  difficulty: "medium",
  skills: "Java, Spring Boot, SQL",
  number_of_questions: 5,
  max_adaptive_questions: 3,
  resume_id: "",
  personalize: false,
};

function getErrorMessage(error, fallback) {
  const detail = error.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg || "Invalid input").join(". ");
  }
  return error.response?.data?.message || error.message || fallback;
}

function EvaluationDetails({ evaluation }) {
  if (!evaluation) return null;

  const renderValue = (value) => {
    if (Array.isArray(value)) {
      return value.length > 0 ? value.join(", ") : "None provided";
    }

    if (typeof value === "object" && value !== null) {
      return JSON.stringify(value);
    }

    return value ?? "Not provided";
  };

  return (
    <section className="evaluation-panel">
      <span className="interview-label">AI ANSWER EVALUATION</span>

      <div className="evaluation-score">
        {evaluation.score ?? "N/A"}
        {evaluation.score !== undefined ? "/100" : ""}
      </div>

      {evaluation.feedback && (
        <div className="evaluation-section">
          <h3>Feedback</h3>
          <p>{renderValue(evaluation.feedback)}</p>
        </div>
      )}

      {evaluation.strengths && (
        <div className="evaluation-section">
          <h3>Strengths</h3>
          <p>{renderValue(evaluation.strengths)}</p>
        </div>
      )}

      {evaluation.improvements && (
        <div className="evaluation-section">
          <h3>Areas to improve</h3>
          <p>{renderValue(evaluation.improvements)}</p>
        </div>
      )}

      {evaluation.matched_topics && (
        <div className="evaluation-section">
          <h3>Topics covered</h3>
          <p>{renderValue(evaluation.matched_topics)}</p>
        </div>
      )}

      {evaluation.missing_topics && (
        <div className="evaluation-section">
          <h3>Topics to learn</h3>
          <p>{renderValue(evaluation.missing_topics)}</p>
        </div>
      )}
    </section>
  );
}

function Interview() {
  const location = useLocation();
  const [config, setConfig] = useState(() => {
    const incoming = location.state;
    if (
      !incoming ||
      typeof incoming.job_title !== "string" ||
      !Array.isArray(incoming.skills)
    ) {
      return initialConfig;
    }
    return {
      ...initialConfig,
      job_title: incoming.job_title,
      skills: incoming.skills.join(", "),
      personalize: incoming.personalize === true,
      number_of_questions: 3,
      max_adaptive_questions: 1,
    };
  });

  const [session, setSession] = useState(null);
  const [sessionId, setSessionId] = useState("");

  const [currentQuestion, setCurrentQuestion] = useState(null);
  const [answerText, setAnswerText] = useState("");
  const [evaluation, setEvaluation] = useState(null);

  const [answeredCount, setAnsweredCount] = useState(0);
  const [report, setReport] = useState(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [answerSubmitted, setAnswerSubmitted] = useState(false);
  const [resumes, setResumes] = useState([]);
  const [pastSessions, setPastSessions] = useState([]);
  const [sessionsLoading, setSessionsLoading] = useState(false);

  useEffect(() => {
    loadInitialData();
  }, []);

  async function loadInitialData() {
    setSessionsLoading(true);
    try {
      const [resumeRes, sessionRes] = await Promise.allSettled([
        api.get("/resumes/my_resumes"),
        api.get("/interviews/sessions"),
      ]);
      if (resumeRes.status === "fulfilled" && Array.isArray(resumeRes.value.data)) {
        setResumes(resumeRes.value.data);
      }
      if (sessionRes.status === "fulfilled") {
        setPastSessions(sessionRes.value.data?.sessions || []);
      }
    } finally {
      setSessionsLoading(false);
    }
  }

  async function openPastReport(pastSession) {
    setLoading(true);
    setError("");
    try {
      if (pastSession.status === "completed") {
        const res = await api.get(`/interviews/sessions/${pastSession._id}/report`);
        setSession(pastSession);
        setSessionId(pastSession._id);
        setReport(res.data);
      } else {
        setSession(pastSession);
        setSessionId(pastSession._id);
        setReport(null);
        await fetchNextQuestion(pastSession._id);
      }
    } catch (err) {
      setError(getErrorMessage(err, "Unable to load interview session."));
    } finally {
      setLoading(false);
    }
  }

  function updateConfig(field, value) {
    setConfig((previous) => ({
      ...previous,
      [field]: value,
    }));
  }

  function resetInterview() {
    setConfig(initialConfig);
    setSession(null);
    setSessionId("");
    setCurrentQuestion(null);
    setAnswerText("");
    setEvaluation(null);
    setAnsweredCount(0);
    setReport(null);
    setLoading(false);
    setError("");
    setAnswerSubmitted(false);
    loadInitialData();
  }

  // Lesson 17.1: Create a session using the backend.
  async function startInterview(event) {
    event.preventDefault();

    setLoading(true);
    setError("");

    try {
      const skills = config.skills
        .split(",")
        .map((skill) => skill.trim())
        .filter(Boolean);

      const payload = {
        job_title: config.job_title.trim(),
        interview_type: config.interview_type,
        difficulty: config.difficulty,
        skills,
        number_of_questions: Number(config.number_of_questions),
        max_adaptive_questions: Number(config.max_adaptive_questions),
        resume_id: config.resume_id.trim() || null,
        personalize: config.personalize,
      };

      const response = await api.post(
        "/interviews/sessions",
        payload
      );

      const createdSession = response.data.session;
      const createdSessionId = createdSession?._id;

      if (!createdSessionId) {
        throw new Error("The server did not return a session ID.");
      }

      setSession(createdSession);
      setSessionId(createdSessionId);

      // Fetch the first question immediately.
      await fetchNextQuestion(createdSessionId);

    } catch (err) {
      setError(
        getErrorMessage(err, "Unable to start the interview.")
      );
    } finally {
      setLoading(false);
    }
  }

  // Lessons 17.2 and 17.3: Fetch the next unanswered question.
  async function fetchNextQuestion(id = sessionId) {
    if (!id) return;

    try {
      const response = await api.get(
        `/interviews/sessions/${id}/next-question`
      );

      setCurrentQuestion(response.data);
      setAnswerText("");
      setEvaluation(null);
      setAnswerSubmitted(false);
      setError("");

    } catch (err) {
      // The backend returns 404 when there are no unanswered questions.
      if (err.response?.status === 404) {
        await completeInterview(id);
        return;
      }

      throw err;
    }
  }

  // Lesson 17.2: Submit the answer for AI evaluation.
  async function submitAnswer() {
    if (!answerText.trim()) {
      setError("Please enter your answer before submitting.");
      return;
    }

    if (!currentQuestion || !sessionId) {
      setError("No active interview question was found.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await api.post(
        `/interviews/sessions/${sessionId}/answers`,
        {
          question_id: currentQuestion.question_id,
          answer_text: answerText.trim(),
        }
      );

      const answerResult = response.data.result;

      setEvaluation(answerResult?.evaluation || null);
      setAnsweredCount((previous) => previous + 1);
      setAnswerSubmitted(true);

    } catch (err) {
      setError(
        getErrorMessage(err, "Unable to submit your answer.")
      );
    } finally {
      setLoading(false);
    }
  }

  // Fetch the next question after the candidate reads the evaluation.
  async function continueInterview() {
    setLoading(true);
    setError("");

    try {
      await fetchNextQuestion();

    } catch (err) {
      setError(
        getErrorMessage(err, "Unable to load the next question.")
      );
    } finally {
      setLoading(false);
    }
  }

  // Lesson 17.3: Complete the session and retrieve the final report.
  async function completeInterview(id = sessionId) {
    try {
      await api.post(
        `/interviews/sessions/${id}/complete`
      );

      const response = await api.get(
        `/interviews/sessions/${id}/report`
      );

      setReport(response.data);
      setCurrentQuestion(null);
      setEvaluation(null);
      setAnswerText("");
      setAnswerSubmitted(false);
      setError("");

    } catch (err) {
      throw new Error(
        getErrorMessage(err, "Unable to complete the interview.")
      );
    }
  }

  // Configuration screen.
  if (!session) {
    return (
      <main className="interview-page">
        <div className="interview-heading">
          <span className="interview-label">AI INTERVIEW MODULE</span>
          <h1>Prepare for your next interview</h1>
          <p>
            Configure a practice session and receive AI-powered
            feedback on your answers.
          </p>
        </div>

        <form
          className="interview-panel config-panel"
          onSubmit={startInterview}
        >
          <h2>Interview configuration</h2>

          <label>
            Target job role
            <input
              value={config.job_title}
              onChange={(event) =>
                updateConfig("job_title", event.target.value)
              }
              minLength={2}
              maxLength={100}
              required
              placeholder="e.g. Java Developer"
            />
          </label>

          <label>
            Interview type
            <select
              value={config.interview_type}
              onChange={(event) =>
                updateConfig("interview_type", event.target.value)
              }
            >
              <option value="technical">Technical</option>
              <option value="hr">HR</option>
              <option value="mixed">Mixed</option>
            </select>
          </label>

          <label>
            Difficulty
            <select
              value={config.difficulty}
              onChange={(event) =>
                updateConfig("difficulty", event.target.value)
              }
            >
              <option value="easy">Easy</option>
              <option value="medium">Medium</option>
              <option value="hard">Hard</option>
            </select>
          </label>

          <label>
            <span>
              <input
                type="checkbox"
                checked={config.personalize}
                onChange={(event) =>
                  updateConfig("personalize", event.target.checked)
                }
                style={{ width: "auto", marginRight: 8 }}
              />
              Personalize using my previous performance
            </span>
            <span style={{ fontWeight: 400 }}>
              May adjust difficulty and prioritize weak, missing or unverified
              skills. Recent questions may be used by AI to avoid repetition.
            </span>
          </label>

          <label>
            Skills (comma-separated)
            <input
              value={config.skills}
              onChange={(event) =>
                updateConfig("skills", event.target.value)
              }
              placeholder="Java, Python, SQL"
            />
          </label>

          <label>
            Number of questions
            <input
              type="number"
              min="1"
              max="10"
              value={config.number_of_questions}
              onChange={(event) =>
                updateConfig("number_of_questions", event.target.value)
              }
              required
            />
          </label>

          <label>
            Maximum adaptive questions
            <input
              type="number"
              min="0"
              max="3"
              value={config.max_adaptive_questions}
              onChange={(event) =>
                updateConfig("max_adaptive_questions", event.target.value)
              }
              required
            />
          </label>

          <label>
            Use parsed resume (optional)
            <select
              value={config.resume_id}
              onChange={(event) =>
                updateConfig("resume_id", event.target.value)
              }
            >
              <option value="">None (use skills listed above)</option>
              {resumes.map((resume) => {
                const rid = resume.id || resume._id;
                return (
                  <option key={rid} value={rid}>
                    {resume.original_filename} ({resume.file_type?.toUpperCase()})
                  </option>
                );
              })}
            </select>
          </label>

          <div className="demo-notice">
            <strong>AI-powered practice</strong>
            <p>
              Questions are generated by your backend.
              Your answers are evaluated by the AI evaluation service.
              Follow-up questions may be added based on your performance.
            </p>
          </div>

          {error && <p className="form-error">{error}</p>}

          <button
            className="interview-primary"
            type="submit"
            disabled={loading}
          >
            {loading ? "Creating session..." : "Start interview →"}
          </button>
        </form>

        <section className="interview-panel past-sessions-panel">
          <div className="past-sessions-header">
            <div>
              <h2>Past Interview Sessions</h2>
              <p>Resume an active interview or review completed reports.</p>
            </div>
            <button
              type="button"
              className="interview-secondary"
              onClick={loadInitialData}
              disabled={sessionsLoading}
            >
              {sessionsLoading ? "Loading..." : "↻ Refresh"}
            </button>
          </div>

          {pastSessions.length === 0 ? (
            <p className="past-sessions-empty">
              No interview sessions yet. Start your first mock interview above!
            </p>
          ) : (
            <div className="past-sessions-list">
              {pastSessions.map((item) => (
                <article className="past-session-item" key={item._id}>
                  <div>
                    <strong>{item.job_title}</strong>
                    <span>
                      {item.interview_type?.toUpperCase()} · {item.difficulty} ·{" "}
                      {item.questions?.length || 0} questions ·{" "}
                      {item.created_at
                        ? new Date(item.created_at).toLocaleDateString()
                        : ""}
                    </span>
                  </div>

                  <div className="past-session-actions">
                    <span
                      className={`session-status-badge ${
                        item.status === "completed" ? "completed" : "active"
                      }`}
                    >
                      {item.status?.replaceAll("_", " ")}
                    </span>
                    <button
                      type="button"
                      className="interview-secondary"
                      onClick={() => openPastReport(item)}
                      disabled={loading}
                    >
                      {item.status === "completed" ? "View Report" : "Resume"}
                    </button>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>
      </main>
    );
  }

  // Final report screen.
  if (report) {
    return (
      <main className="interview-page">
        <section className="interview-panel result-panel">
          <span className="interview-label">INTERVIEW REPORT</span>

          <div className="result-score">
            {report.average_score ?? 0}%
          </div>

          <h1>Interview completed</h1>

          <p>
            Your interview performance report is ready.
          </p>

          <div className="report-summary">
            <div>
              <strong>{report.job_title}</strong>
              <span>Target role</span>
            </div>

            <div>
              <strong>{report.answered_questions}</strong>
              <span>Answered questions</span>
            </div>

            <div>
              <strong>{report.total_questions}</strong>
              <span>Total questions</span>
            </div>

            <div>
              <strong>{report.difficulty}</strong>
              <span>Difficulty</span>
            </div>
          </div>

          <div className="result-list">
            {(report.answers || []).map((item, index) => (
              <article
                className="result-item"
                key={item._id || item.question_id || index}
              >
                <h3>
                  {index + 1}. {item.question_text}
                </h3>

                <p>
                  <strong>Your answer:</strong> {item.answer_text}
                </p>

                <p>
                  <strong>Score:</strong>{" "}
                  {item.evaluation?.score ?? "Not available"}
                </p>

                {item.evaluation?.feedback && (
                  <p>
                    <strong>Feedback:</strong>{" "}
                    {item.evaluation.feedback}
                  </p>
                )}

                {item.evaluation?.strengths && (
                  <p>
                    <strong>Strengths:</strong>{" "}
                    {Array.isArray(item.evaluation.strengths)
                      ? item.evaluation.strengths.join(", ")
                      : item.evaluation.strengths}
                  </p>
                )}

                {item.evaluation?.improvements && (
                  <p>
                    <strong>Improvements:</strong>{" "}
                    {Array.isArray(item.evaluation.improvements)
                      ? item.evaluation.improvements.join(", ")
                      : item.evaluation.improvements}
                  </p>
                )}
              </article>
            ))}
          </div>

          <button
            className="interview-primary"
            onClick={resetInterview}
          >
            Start another interview
          </button>
        </section>
      </main>
    );
  }

  // Active interview screen.
  return (
    <main className="interview-page">
      <div className="interview-heading">
        <span className="interview-label">
          MOCK INTERVIEW · {session.interview_type?.toUpperCase()}
        </span>

        <h1>{session.job_title}</h1>

        <p>
          Difficulty: {session.difficulty} · Answered: {answeredCount}
        </p>
        {session.personalization?.enabled && (
          <p>
            Personalized · Priority skills:{" "}
            {session.personalization.priority_skills?.join(", ") ||
              "General role practice"}
            {" · "}
            {session.question_source === "question_bank"
              ? "Question bank fallback"
              : "AI-generated questions"}
          </p>
        )}
      </div>

      <section className="interview-panel question-panel">
        {currentQuestion && (
          <>
            <div className="question-progress">
              <span>Question {answeredCount + 1}</span>
              <span>
                {currentQuestion.is_adaptive
                  ? "Adaptive follow-up"
                  : currentQuestion.category}
              </span>
            </div>

            <div className="question-metadata">
              <span>Skill: {currentQuestion.skill}</span>
              <span>Difficulty: {currentQuestion.difficulty}</span>
            </div>

            <h2>{currentQuestion.question}</h2>

            {!answerSubmitted ? (
              <>
                <label className="answer-label" htmlFor="answer">
                  Your answer
                </label>

                <textarea
                  id="answer"
                  rows="7"
                  maxLength={10000}
                  value={answerText}
                  onChange={(event) =>
                    setAnswerText(event.target.value)
                  }
                  placeholder="Explain your answer clearly..."
                />

                {error && <p className="form-error">{error}</p>}

                <div className="question-actions">
                  <button
                    className="interview-primary"
                    onClick={submitAnswer}
                    disabled={loading}
                  >
                    {loading ? "Evaluating answer..." : "Submit answer"}
                  </button>
                </div>
              </>
            ) : (
              <>
                <p className="submitted-answer">
                  <strong>Your answer:</strong> {answerText}
                </p>

                <EvaluationDetails evaluation={evaluation} />

                {error && <p className="form-error">{error}</p>}

                <div className="question-actions">
                  <button
                    className="interview-primary"
                    onClick={continueInterview}
                    disabled={loading}
                  >
                    {loading ? "Loading..." : "Continue →"}
                  </button>
                </div>
              </>
            )}
          </>
        )}
      </section>
    </main>
  );
}

export default Interview;
