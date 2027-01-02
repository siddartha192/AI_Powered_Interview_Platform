import { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import api from "../api/axios";

function getErrorMessage(error) {
  const detail = error.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg || "Invalid input").join(". ");
  }
  return "Unable to generate preparation plan. Please try again.";
}

function PreparationPlan() {
  const location = useLocation();
  const incoming = location.state || {};
  const [role, setRole] = useState(incoming.target_role || "");
  const [skills, setSkills] = useState(
    Array.isArray(incoming.required_skills)
      ? incoming.required_skills.join(", ")
      : ""
  );
  const [days, setDays] = useState(7);
  const [minutes, setMinutes] = useState(60);
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function generatePlan(event) {
    event.preventDefault();
    if (loading) return;

    setError("");
    setPlan(null);
    const requiredSkills = skills.split(",").map((s) => s.trim()).filter(Boolean);
    if (role.trim().length < 2 || role.trim().length > 100) {
      setError("Enter a target role of 2–100 characters.");
      return;
    }
    if (!requiredSkills.length || requiredSkills.length > 30 ||
        requiredSkills.some((s) => s.length > 100)) {
      setError("Enter 1–30 comma-separated skills, each up to 100 characters.");
      return;
    }
    setLoading(true);
    try {
      const response = await api.post("/preparation-plans/generate", {
        target_role: role.trim(),
        required_skills: requiredSkills,
        days: Number(days),
        minutes_per_day: Number(minutes),
      });
      setPlan(response.data);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="cp-page">
      <section className="cp-header">
        <div>
          <p className="eyebrow">PERSONALIZED PREPARATION</p>
          <h1>Your preparation plan</h1>
          <p>Build a study schedule based on your current skill evidence and available time.</p>
        </div>
      </section>

      <section className="cp-card">
        <form className="cp-form" onSubmit={generatePlan}>
          <div className="cp-form-grid">
            <div className="cp-field">
              <label htmlFor="plan-role">Target job role</label>
              <input id="plan-role" value={role} onChange={(e) => setRole(e.target.value)}
                placeholder="Java Backend Developer" minLength={2} maxLength={100} required />
            </div>
            <div className="cp-field">
              <label htmlFor="plan-skills">Required skills (comma-separated)</label>
              <input id="plan-skills" value={skills} onChange={(e) => setSkills(e.target.value)}
                placeholder="Java, SQL, Spring Boot" required />
            </div>
            <div className="cp-field">
              <label htmlFor="plan-days">Number of days</label>
              <input id="plan-days" type="number" value={days} min={1} max={30}
                onChange={(e) => setDays(e.target.value)} required />
            </div>
            <div className="cp-field">
              <label htmlFor="plan-minutes">Minutes per day</label>
              <input id="plan-minutes" type="number" value={minutes} min={15} max={180}
                onChange={(e) => setMinutes(e.target.value)} required />
            </div>
          </div>
          <div>
            <button className="primary-button" type="submit" disabled={loading}>
              {loading ? "Analyzing your skills..." : "Generate preparation plan"}
            </button>
          </div>
        </form>
      </section>

      {error && <div role="alert" className="resume-alert resume-alert-error">{error}</div>}

      {plan && (
        <>
          <section className="cp-card">
            <h2>{plan.target_role}</h2>
            <p className="cp-muted">
              {plan.days} days · {plan.minutes_per_day} minutes/day · {plan.total_minutes} total minutes
            </p>
            <div className="cp-grid-3">
              {[
                ["Demonstrated readiness", plan.readiness_score],
                ["Skill coverage", plan.skill_coverage_percentage],
                ["Assessment coverage", plan.assessment_coverage_percentage],
              ].map(([label, value]) => (
                <div className="cp-subbox" key={label}>
                  <span className="cp-muted">{label}</span>
                  <h2>{value}%</h2>
                </div>
              ))}
            </div>
            <h3>Priority skills</h3>
            <div className="skill-tags">
              {plan.priority_skills.length
                ? plan.priority_skills.map((skill) => <span key={skill}>{skill}</span>)
                : <p className="cp-muted">All target skills have strong assessment scores.</p>}
            </div>
            {plan.unscheduled_skills.length > 0 && (
              <p className="cp-muted">
                Not scheduled: {plan.unscheduled_skills.join(", ")}. Increase the number of days to cover them.
              </p>
            )}
            <p className="cp-muted">
              This schedule uses skill evidence and scheduling rules. It is not saved as a progress tracker.
              Unassessed skills are not proven weaknesses. Regenerate after new assessments to update the plan.
            </p>
            <div className="cp-actions">
              <Link className="cp-secondary-btn" to="/company-roadmaps">Explore company roadmaps</Link>
              <Link className="cp-secondary-btn" to="/performance-report">View performance report</Link>
              <Link className="cp-secondary-btn" to="/jobs">Explore jobs</Link>
            </div>
          </section>

          <div className="cp-grid-2">
            {plan.schedule.map((day) => (
              <article key={day.day} className="cp-card">
                <div className="cp-row-between">
                  <h2>Day {day.day} · {day.skill}</h2>
                  <span className={`cp-badge ${day.status === "missing" ? "bad" : day.status === "unverified" ? "warn" : day.status}`}>
                    {day.status.replaceAll("_", " ")}
                  </span>
                </div>
                <p className="cp-muted">
                  Assessment score: {day.score == null ? "Not assessed" : `${day.score}%`}
                </p>
                {day.tasks.map((task) => (
                  <div className="cp-subbox" key={task.title}>
                    <div className="cp-row-between">
                      <strong>{task.title}</strong>
                      <span>{task.minutes} min</span>
                    </div>
                    <p className="cp-muted">{task.instruction}</p>
                  </div>
                ))}
                <p className="cp-muted"><strong>Goal:</strong> {day.evidence_goal}</p>
                <div className="cp-actions">
                  <Link className="primary-button" to="/interview" state={{
                    job_title: plan.target_role, skills: [day.skill], personalize: true,
                  }}>Focused mock interview</Link>
                  <Link className="cp-secondary-btn" to="/coding-practice">Coding practice</Link>
                </div>
              </article>
            ))}
          </div>
        </>
      )}
    </div>
  );
}

export default PreparationPlan;
