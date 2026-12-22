import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../api/axios";

function SkillAnalysis() {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [rebuilding, setRebuilding] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  // Target role gap analysis
  const [targetRole, setTargetRole] = useState("Java Backend Developer");
  const [requiredSkills, setRequiredSkills] = useState(
    "Java, OOP, SQL, Spring Boot, REST API, Data Structures"
  );
  const [analyzing, setAnalyzing] = useState(false);
  const [gapResult, setGapResult] = useState(null);

  useEffect(() => {
    loadSkillProfile();
  }, []);

  async function loadSkillProfile() {
    setLoading(true);
    setError("");

    try {
      const res = await api.get("/skill-profile/me");

      setProfile(res.data);
    } catch (err) {
      if (err.response?.status === 404) {
        await rebuildSkillProfile(true);
      } else {
        setError(
          getErrorMessage(
            err,
            "Unable to load skill profile."
          )
        );
      }
    } finally {
      setLoading(false);
    }
  }

  async function rebuildSkillProfile(silent = false) {
    setRebuilding(true);
    setError("");
    setMessage("");
    setGapResult(null);

    try {
      const res = await api.post("/skill-profile/rebuild");

      setProfile(res.data.profile);

      if (!silent) {
        setMessage(
          "Skill profile recalculated from all platform activity."
        );
      }
    } catch (err) {
      setError(
        getErrorMessage(
          err,
          "Unable to rebuild skill profile."
        )
      );
    } finally {
      setRebuilding(false);
    }
  }

  async function handleGapAnalysis(event) {
    event.preventDefault();

    if (loading || rebuilding || analyzing) {
      return;
    }

    setError("");
    setMessage("");
    setGapResult(null);

    const skillsList = [
      ...new Set(
        requiredSkills
          .split(",")
          .map((skill) => skill.trim())
          .filter(Boolean)
      ),
    ];

    if (targetRole.trim().length < 2) {
      setError("Enter a valid target job role.");
      return;
    }

    if (targetRole.trim().length > 120) {
      setError("Target role must not exceed 120 characters.");
      return;
    }

    if (skillsList.length === 0 || skillsList.length > 30) {
      setError("Enter between 1 and 30 required skills.");
      return;
    }

    if (skillsList.some((skill) => skill.length > 100)) {
      setError("Skill names must not exceed 100 characters.");
      return;
    }

    setAnalyzing(true);

    try {
      const res = await api.post(
        "/skill-profile/gap-analysis",
        {
          target_role: targetRole.trim(),
          required_skills: skillsList,
        }
      );

      setGapResult(res.data);

      const updated = await api.get("/skill-profile/me");

      setProfile(updated.data);

      setMessage("Target role skill gap analysis completed.");
    } catch (err) {
      setError(
        getErrorMessage(
          err,
          "Unable to run or refresh skill gap analysis."
        )
      );
    } finally {
      setAnalyzing(false);
    }
  }

  function formatLevel(level) {
    return (level || "resume_listed").replaceAll("_", " ");
  }

  return (
    <div className="cp-page">
      <section className="cp-header">
        <div>
          <p className="eyebrow">SKILL INTELLIGENCE</p>
          <h1>AI-Powered Skill Gap Analysis</h1>
          <p>
            Combines evidence from your parsed resumes, candidate profile, mock
            interviews, coding submissions, ATS analyses, and roadmap progress.
          </p>
        </div>

        <div className="cp-actions">
          <button
            type="button"
            className="primary-button"
            onClick={() => rebuildSkillProfile(false)}
            disabled={loading || rebuilding || analyzing}
          >
            {rebuilding ? "Recalculating..." : "↻ Rebuild Skill Profile"}
          </button>
        </div>
      </section>

      {error && <div className="resume-alert resume-alert-error">{error}</div>}
      {message && (
        <div className="resume-alert resume-alert-success">{message}</div>
      )}

      {loading ? (
        <div className="cp-card">Loading skill profile...</div>
      ) : (
        <>
          {/* Summary KPI cards */}
          <section className="stats-grid" style={{ marginBottom: 22 }}>
            <article className="stat-card">
              <div className="module-icon purple">⭐</div>
              <div>
                <p>Overall Skill Score</p>
                <h3>
                  {profile?.overall_score != null
                    ? `${profile.overall_score}%`
                    : "Not assessed"}
                </h3>
              </div>
            </article>

            <article className="stat-card">
              <div className="module-icon blue">🧠</div>
              <div>
                <p>Total Skills Tracked</p>
                <h3>{profile?.skills?.length || 0}</h3>
              </div>
            </article>

            <article className="stat-card">
              <div className="module-icon green">💻</div>
              <div>
                <p>Coding Average</p>
                <h3>
                  {profile?.coding_average_score != null
                    ? `${profile.coding_average_score}%`
                    : "No submissions"}
                </h3>
              </div>
            </article>

            <article className="stat-card">
              <div className="module-icon orange">🧭</div>
              <div>
                <p>Roadmap Topics Done</p>
                <h3>{profile?.roadmap_completed_topics || 0}</h3>
              </div>
            </article>
          </section>

          {/* Strengths & Improvement Areas */}
          <section className="cp-card">
            <div className="strength-improvement-grid">
              <div>
                <h3>Verified Strengths (80%+)</h3>
                {profile?.strengths?.length > 0 ? (
                  <div className="skill-tags">
                    {profile.strengths.map((item) => (
                      <span className="matched-skill" key={item}>
                        ✓ {item}
                      </span>
                    ))}
                  </div>
                ) : (
                  <p className="cp-muted">
                    Complete mock interviews or coding problems to verify
                    strengths.
                  </p>
                )}
              </div>

              <div>
                <h3>Needs Improvement (&lt;65%)</h3>
                {profile?.improvement_areas?.length > 0 ? (
                  <div className="skill-tags">
                    {profile.improvement_areas.map((item) => (
                      <span className="missing-skill" key={item}>
                        {item}
                      </span>
                    ))}
                  </div>
                ) : (
                  <p className="cp-muted">
                    No weak evaluated areas flagged right now.
                  </p>
                )}
              </div>
            </div>

            {profile?.missing_skills_from_analyses?.length > 0 && (
              <div style={{ marginTop: 18 }}>
                <h3>Missing Skills Seen in Recent ATS Checks</h3>
                <div className="skill-tags">
                  {profile.missing_skills_from_analyses.map((skill) => (
                    <span className="missing-skill" key={skill}>
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </section>

          {/* Full skill matrix */}
          <section className="cp-card">
            <h2>Your Skill Matrix</h2>
            {!profile?.skills || profile.skills.length === 0 ? (
              <p className="cp-muted">
                No skills detected yet. Upload and parse a resume, complete an
                interview, or solve coding challenges.
              </p>
            ) : (
              <div className="cp-table-wrap">
                <table className="cp-table">
                  <thead>
                    <tr>
                      <th>Skill</th>
                      <th>Category</th>
                      <th>Status</th>
                      <th>Score</th>
                      <th>Evidence</th>
                    </tr>
                  </thead>
                  <tbody>
                    {profile.skills.map((skill) => (
                      <tr key={skill.skill_name}>
                        <td>
                          <strong>{skill.skill_name}</strong>
                        </td>
                        <td>{skill.category || "Technical"}</td>
                        <td>
                          <span className={`cp-badge ${skill.level}`}>
                            {formatLevel(skill.level)}
                          </span>
                        </td>
                        <td>
                          {skill.score != null ? `${skill.score}%` : "Unassessed"}
                        </td>
                        <td className="cp-muted">
                          {[
                            skill.resume_evidence && "Resume",
                            skill.profile_evidence && "Profile",
                            skill.interview_count > 0 &&
                              `Interviews (${skill.interview_count})`,
                            skill.coding_count > 0 &&
                              `Coding (${skill.coding_count})`,
                          ]
                            .filter(Boolean)
                            .join(" · ") || "Detected"}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>

          {/* Target role skill gap analyzer */}
          <section className="cp-card">
            <p className="eyebrow">TARGET ROLE CHECKER</p>
            <h2>Compare Against a Target Role</h2>
            <p className="cp-muted">
              Enter your target job title and required skills to compute your
              readiness score and prioritized study recommendations.
            </p>

            <form className="cp-form" onSubmit={handleGapAnalysis}>
              <div className="cp-form-grid">
                <div className="cp-field">
                  <label htmlFor="target-role">Target Job Role</label>
                  <input
                    id="target-role"
                    value={targetRole}
                    onChange={(e) => setTargetRole(e.target.value)}
                    placeholder="e.g. Java Backend Developer"
                    required
                  />
                </div>

                <div className="cp-field">
                  <label htmlFor="target-skills">
                    Required Skills (comma-separated)
                  </label>
                  <input
                    id="target-skills"
                    value={requiredSkills}
                    onChange={(e) => setRequiredSkills(e.target.value)}
                    placeholder="Java, Spring Boot, SQL, REST API"
                    required
                  />
                </div>
              </div>

              <div>
                <button
                  type="submit"
                  className="primary-button"
                  disabled={loading || rebuilding || analyzing}
                >
                  {analyzing ? "Analyzing..." : "Analyze Skill Gap"}
                </button>
              </div>
            </form>

            {gapResult && (
              <div style={{ marginTop: 22 }}>
                <div className="score-summary">
                  <div
                    className={`score-circle ${
                      gapResult.readiness_score >= 75
                        ? "score-good"
                        : gapResult.readiness_score >= 50
                        ? "score-medium"
                        : "score-low"
                    }`}
                  >
                    {gapResult.readiness_score}%
                  </div>

                  <div>
                    <h3>
                      {gapResult.target_role} — Demonstrated Readiness
                    </h3>

                    <p>
                      Strong: {gapResult.matched_skills.length}
                      {" · "}
                      Developing: {gapResult.developing_skills.length}
                      {" · "}
                      Unverified: {gapResult.unverified_skills.length}
                      {" · "}
                      Weak: {gapResult.weak_skills.length}
                      {" · "}
                      Missing: {gapResult.missing_skills.length}
                    </p>

                    <p className="cp-muted">
                      Unassessed skills do not contribute to demonstrated
                      readiness until evaluated.
                    </p>
                  </div>
                </div>

                <section
                  className="stats-grid"
                  style={{ marginTop: 20 }}
                >
                  <article className="stat-card">
                    <div className="module-icon blue">🎯</div>

                    <div>
                      <p>Required Skill Coverage</p>

                      <h3>
                        {gapResult.skill_coverage_percentage}%
                      </h3>
                    </div>
                  </article>

                  <article className="stat-card">
                    <div className="module-icon green">📊</div>

                    <div>
                      <p>Assessment Coverage</p>

                      <h3>
                        {gapResult.assessment_coverage_percentage}%
                      </h3>
                    </div>
                  </article>
                </section>

                <div className="cp-table-wrap" style={{ marginTop: 16 }}>
                  <table className="cp-table">
                    <thead>
                      <tr>
                        <th>Required Skill</th>
                        <th>Status</th>
                        <th>Score</th>
                        <th>Recommendation</th>
                      </tr>
                    </thead>
                    <tbody>
                      {gapResult.skill_breakdown.map((row) => (
                        <tr key={row.skill}>
                          <td>
                            <strong>{row.skill}</strong>
                          </td>
                          <td>
                            <span
                              className={`cp-badge ${
                                row.status === "missing"
                                  ? "bad"
                                  : row.status === "unverified"
                                  ? "warn"
                                  : row.status
                              }`}
                            >
                              {row.status.replaceAll("_", " ")}
                            </span>
                          </td>
                          <td>
                            {row.score != null ? `${row.score}%` : "N/A"}
                          </td>
                          <td className="cp-muted">{row.recommendation}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                {gapResult.recommendations?.length > 0 && (
                  <div style={{ marginTop: 16 }}>
                    <h3>Action Plan</h3>
                    <ul className="recommendation-list">
                      {gapResult.recommendations.map((rec, i) => (
                        <li key={i}>{rec}</li>
                      ))}
                    </ul>
                  </div>
                )}

                <div
                  className="cp-actions"
                  style={{
                    marginTop: 20,
                    display: "flex",
                    flexWrap: "wrap",
                    gap: 10,
                  }}
                >
                  <Link
                    to="/interview"
                    className="primary-button"
                  >
                    Practice Mock Interview
                  </Link>

                  <Link
                    to="/coding-practice"
                    className="primary-button"
                  >
                    Improve Coding Skills
                  </Link>

                  <Link
                    to="/company-roadmaps"
                    className="primary-button"
                  >
                    Explore Company Roadmaps
                  </Link>
                </div>
              </div>
            )}
          </section>
        </>
      )}
    </div>
  );
}


function getErrorMessage(error, fallback) {
  const detail = error.response?.data?.detail;

  if (typeof detail === "string") {
    return detail;
  }

  if (Array.isArray(detail)) {
    return detail
      .map((item) => item.msg || "Invalid input")
      .join(". ");
  }

  return fallback;
}

export default SkillAnalysis;