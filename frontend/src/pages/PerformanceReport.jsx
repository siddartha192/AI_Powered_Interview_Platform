
import { useEffect, useState } from "react";
import api from "../api/axios";

function formatScore(score) {
  return score == null
    ? "Not assessed"
    : `${Number(score).toFixed(1)}%`;
}

function ScoreBar({ label, score }) {
  return (
    <div className="performance-metric">
      <div className="cp-row-between">
        <strong>{label}</strong>
        <span>{formatScore(score)}</span>
      </div>

      {score != null && (
        <progress
          className="performance-progress"
          value={score}
          max={100}
          aria-label={label}
        />
      )}
    </div>
  );
}

function PerformanceReport() {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    loadReport();
  }, []);

  async function loadReport() {
    setLoading(true);
    setError("");

    try {
      const response = await api.get(
        "/performance-reports/me"
      );

      setReport(response.data);
    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : "Unable to load your performance report."
      );
    } finally {
      setLoading(false);
    }
  }

  function printReport() {
    window.print();
  }

  const statistics = report
    ? [
        ["Completed Interview Assessments",
          report.interview.assessed_attempts, "🎯", "purple"],

        ["Coding Submissions",
          report.coding.total_attempts, "💻", "blue"],

        ["Skills Identified",
          report.total_skills, "🧠", "pink"],

        ["Assessed Skills",
          report.assessed_skills, "⭐", "green"],

        ["Uploaded Resumes",
          report.total_resumes, "📄", "blue"],

        ["Resume Analyses",
          report.total_resume_analyses, "📊", "orange"],

        ["Completed Roadmap Topics",
          report.roadmap_completed_topics, "🧭", "green"],

        ["Job Applications",
          report.total_applications, "📨", "cyan"],
      ]
    : [];

  return (
    <div className="cp-page performance-report">
      <section className="cp-header">
        <div>
          <p className="eyebrow">
            CAREERPILOT INTELLIGENCE
          </p>

          <h1>Candidate Performance Report</h1>

          <p>
            Understand your assessment results,
            demonstrated skills and preparation progress.
          </p>
        </div>

        <div className="cp-actions report-controls">
          <button
            className="refresh-button"
            onClick={loadReport}
            disabled={loading}
          >
            {loading ? "Loading..." : "↻ Refresh"}
          </button>

          <button
            className="primary-button"
            onClick={printReport}
            disabled={!report || loading || !!error}
          >
            Print / Save PDF
          </button>
        </div>
      </section>

      {error && (
        <div className="resume-alert resume-alert-error">
          {error}
        </div>
      )}

      {loading ? (
        <div className="cp-card">
          Generating your performance report...
        </div>
      ) : !error && report ? (
        <>
          <section className="cp-card">
            <h2>Assessment Overview</h2>

            <div className="score-summary">
              <div
                className={`score-circle ${
                  report.assessment_score == null
                    ? ""
                    : report.assessment_score >= 80
                    ? "score-good"
                    : report.assessment_score >= 65
                    ? "score-medium"
                    : "score-low"
                }`}
              >
                {report.assessment_score == null
                  ? "N/A"
                  : `${report.assessment_score}%`}
              </div>

              <div>
                <h3>Assessment Performance</h3>

                <p>
                  Based on available interview and
                  coding assessments.
                </p>

                <p>
                  Assessment coverage:{" "}
                  <strong>
                    {report.assessed_modules}/2 modules
                  </strong>
                </p>

                <p>
                  This score does not represent hiring
                  probability.
                </p>
              </div>
            </div>

            <ScoreBar
              label="Interview Performance"
              score={report.interview.average_score}
            />

            <ScoreBar
              label="Coding Performance"
              score={report.coding.average_score}
            />

            <ScoreBar
              label="Skill Proficiency"
              score={report.overall_skill_score}
            />
          </section>

          <section
            className="stats-grid"
            style={{ marginBottom: 20 }}
          >
            {statistics.map(([label, value, icon, color]) => (
              <article className="stat-card" key={label}>
                <div className={`module-icon ${color}`}>
                  {icon}
                </div>

                <div>
                  <p>{label}</p>
                  <h3>{value}</h3>
                </div>
              </article>
            ))}
          </section>

          <section className="cp-card">
            <h2>Skill Performance</h2>

            <p className="cp-muted">
              Skills without assessment evidence are
              displayed as not assessed.
            </p>

            {report.skills.length === 0 ? (
              <p className="cp-muted">
                No skill profile available.
                Visit Skill Analysis to build your profile.
              </p>
            ) : (
              report.skills.map((skill) => (
                <ScoreBar
                  key={skill.skill_name}
                  label={skill.skill_name}
                  score={skill.score}
                />
              ))
            )}
          </section>

          <div className="cp-grid-2">
            <section className="cp-card">
              <h2>Identified Strengths</h2>

              <div className="skill-tags">
                {report.strengths.length ? (
                  report.strengths.map((skill) => (
                    <span
                      className="matched-skill"
                      key={skill}
                    >
                      {skill}
                    </span>
                  ))
                ) : (
                  <p className="cp-muted">
                    No assessed strengths identified yet.
                  </p>
                )}
              </div>
            </section>

            <section className="cp-card">
              <h2>Areas for Improvement</h2>

              <div className="skill-tags">
                {report.improvement_areas.length ? (
                  report.improvement_areas.map((skill) => (
                    <span
                      className="missing-skill"
                      key={skill}
                    >
                      {skill}
                    </span>
                  ))
                ) : (
                  <p className="cp-muted">
                    No assessed weak skills identified.
                  </p>
                )}
              </div>
            </section>
          </div>

          <section className="cp-card">
            <h2>Job Application Progress</h2>

            <div className="application-status-grid">
              {Object.entries(
                report.application_status_counts || {}
              ).map(([status, count]) => (
                <div
                  className="application-status"
                  key={status}
                >
                  <span>
                    {status.replaceAll("_", " ")}
                  </span>

                  <strong>{count}</strong>
                </div>
              ))}
            </div>
          </section>

          <section className="cp-card">
            <h2>Personalized Preparation Recommendations</h2>

            <ol className="recommendation-list">
              {report.recommendations.map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ol>
          </section>

          <p className="cp-muted">
            Report generated:{" "}
            {new Date(report.generated_at).toLocaleString()}
          </p>
        </>
      ) : null}
    </div>
  );
}

export default PerformanceReport;
