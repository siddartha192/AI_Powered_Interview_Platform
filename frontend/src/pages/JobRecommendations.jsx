import { useCallback, useEffect, useState } from "react";
import api from "../api/axios";
import { Link } from "react-router-dom";

const ELIGIBILITY_LABELS = {
  eligible: "Listed criteria met",
  needs_information: "More information needed",
  not_eligible: "Some criteria not met",
};

function Eligibility({ job }) {
  const info = job.eligibility;
  if (!info) return null;
  const color = info.status === "eligible" ? "good" : info.status === "needs_information" ? "warn" : "bad";
  return (
    <div className="cp-subbox" style={{ margin: 0 }}>
      <span className={`cp-badge ${color}`}>{ELIGIBILITY_LABELS[info.status] || info.status}</span>
      <p className="cp-muted" style={{ margin: "6px 0" }}>{info.summary}</p>
      {info.checks?.length > 0 && (
        <details>
          <summary className="cp-muted">View eligibility criteria</summary>
          {info.checks.map((check) => (
            <div key={check.field} className="cp-row-between">
              <span className="cp-muted">{check.field.replaceAll("_", " ")}: {check.candidate_value ?? "Not provided"}</span>
              <span className={`cp-badge ${check.status === "met" ? "good" : check.status === "unknown" ? "warn" : "bad"}`}>
                {check.status.replaceAll("_", " ")}
              </span>
            </div>
          ))}
        </details>
      )}
      {info.status === "needs_information" && <Link to="/profile">Complete your profile</Link>}
    </div>
  );
}

function JobRecommendations() {
  const [activeTab, setActiveTab] = useState("recommended");
  const [recommendations, setRecommendations] = useState([]);
  const [allJobs, setAllJobs] = useState([]);
  const [applications, setApplications] = useState([]);
  const [resumes, setResumes] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  // Apply modal state
  const [applyingJob, setApplyingJob] = useState(null);
  const [selectedResumeId, setSelectedResumeId] = useState("");
  const [coverLetter, setCoverLetter] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const fetchData = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [recRes, openRes, appRes, resumeRes] = await Promise.allSettled([
        api.get("/jobs/recommendations"),
        api.get("/jobs/"),
        api.get("/applications/my"),
        api.get("/resumes/my_resumes"),
      ]);

      const failed = [recRes, openRes, appRes, resumeRes].filter((r) => r.status === "rejected");
      if (failed.length) setError("Some job information could not be loaded. Please refresh.");
      if (recRes.status === "fulfilled") {
        setRecommendations(recRes.value.data?.recommendations || []);
      }
      if (openRes.status === "fulfilled") {
        setAllJobs(
          Array.isArray(openRes.value.data) ? openRes.value.data : []
        );
      }
      if (appRes.status === "fulfilled") {
        setApplications(
          Array.isArray(appRes.value.data) ? appRes.value.data : []
        );
      }
      if (resumeRes.status === "fulfilled") {
        const list = Array.isArray(resumeRes.value.data)
          ? resumeRes.value.data
          : [];
        setResumes(list);
        setSelectedResumeId((prev) =>
          prev || (list.length > 0 ? list[0].id || list[0]._id : "")
        );
      }
    } catch (err) {
      setError(err.response?.data?.detail || "Unable to load job data.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  function openApplyModal(job) {
    setApplyingJob(job);
    setCoverLetter("");
    setError("");
    setMessage("");
    if (resumes.length > 0 && !selectedResumeId) {
      setSelectedResumeId(resumes[0].id || resumes[0]._id);
    }
  }

  async function handleApply(event) {
    event.preventDefault();
    if (!applyingJob || !selectedResumeId) {
      setError("Please select a resume before applying.");
      return;
    }

    setSubmitting(true);
    setError("");
    try {
      await api.post("/applications/", {
        job_id: applyingJob._id,
        resume_id: selectedResumeId,
        cover_letter: coverLetter.trim() || null,
      });

      setMessage(`Applied to ${applyingJob.title} at ${applyingJob.company_name}!`);
      setApplyingJob(null);
      await fetchData();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to submit job application."
      );
    } finally {
      setSubmitting(false);
    }
  }

  const appliedMap = new Map(
    applications.map((app) => [app.job_id, app.status])
  );

  function renderJobCard(job, isRecommendation = false) {
    const jobId = job._id;
    const appStatus = job.application_status || appliedMap.get(jobId);
    const alreadyApplied = job.already_applied || appliedMap.has(jobId);

    return (
      <article className="cp-item-card" key={jobId}>
        <div className="cp-row-between">
          <div>
            <span className="cp-badge">{job.employment_type || "Full-time"}</span>
            {isRecommendation && (
              <span
                className={`cp-badge ${
                  job.match_score >= 70
                    ? "good"
                    : job.match_score >= 45
                    ? "warn"
                    : "bad"
                }`}
                style={{ marginLeft: 8 }}
              >
                {job.match_score}% Evidence match
              </span>
            )}
          </div>
          <span className="cp-muted">{job.location}</span>
        </div>

        <div>
          <h3 style={{ margin: "4px 0" }}>{job.title}</h3>
          <strong style={{ color: "#6851d9", fontSize: 13 }}>
            {job.company_name}
          </strong>
        </div>

        <p className="cp-muted" style={{ margin: 0 }}>
          {job.description?.slice(0, 180)}
          {(job.description?.length || 0) > 180 ? "..." : ""}
        </p>

        {isRecommendation && job.recommendation_reason && (
          <p style={{ margin: 0, fontSize: 12, color: "#4f46e5" }}>
            {job.recommendation_reason}
          </p>
        )}

        <Eligibility job={job} />
        {isRecommendation && <p className="cp-muted" style={{ margin: 0 }}>
          Required skill coverage: {job.skill_match_percentage}% · Assessed coverage: {job.assessment_coverage}%
        </p>}
        <div className="skill-tags">
          {(job.required_skills || []).map((skill) => {
            const isMatched = (job.matched_skills || []).includes(skill);
            const isMissing = (job.missing_skills || []).includes(skill);
            const isUnverified = (job.unverified_skills || []).includes(skill);
            return (
              <span
                key={skill}
                className={
                  isMatched
                    ? "matched-skill"
                    : isMissing
                    ? "missing-skill"
                    : ""
                }
              >
                {isUnverified ? `${skill} (unassessed)` : isMatched ? `✓ ${skill}` : skill}
              </span>
            );
          })}
        </div>

        <div className="cp-muted">
          {job.eligible_degrees?.length > 0 && <div>Degrees: {job.eligible_degrees.join(", ")}</div>}
          {job.eligible_branches?.length > 0 && <div>Branches: {job.eligible_branches.join(", ")}</div>}
          {job.graduation_years?.length > 0 && <div>Graduation: {job.graduation_years.join(", ")}</div>}
          {job.minimum_cgpa != null && <div>Minimum CGPA: {job.minimum_cgpa}/10</div>}
          {job.preferred_skills?.length > 0 && <div>Preferred skills: {job.preferred_skills.join(", ")}</div>}
          {job.application_deadline && <div>Deadline: {String(job.application_deadline).slice(0, 10)}</div>}
        </div>

        <div className="cp-row-between" style={{ marginTop: "auto" }}>
          <span className="cp-muted">
            Exp: {job.experience_min ?? 0}
            {job.experience_max != null ? `–${job.experience_max}` : "+"} yrs
          </span>

          {alreadyApplied ? (
            <span className={`cp-badge ${appStatus}`}>
              Applied ({(appStatus || "applied").replaceAll("_", " ")})
            </span>
          ) : (
            <button
              type="button"
              className="primary-button"
              onClick={() => openApplyModal(job)}
            >
              Apply Now
            </button>
          )}
        </div>
      </article>
    );
  }

  return (
    <div className="cp-page">
      <section className="cp-header">
        <div>
          <p className="eyebrow">CAREER OPPORTUNITIES</p>
          <h1>Job Recommendations &amp; Applications</h1>
          <p>
            Jobs ranked using published eligibility requirements and skill assessment evidence. Recommendations are advisory, not hiring decisions.
          </p>
        </div>

        <button
          type="button"
          className="refresh-button"
          onClick={fetchData}
          disabled={loading}
        >
          {loading ? "Loading..." : "↻ Refresh"}
        </button>
      </section>

      <div className="cp-tabs">
        <button
          type="button"
          className={`cp-tab ${activeTab === "recommended" ? "active" : ""}`}
          onClick={() => setActiveTab("recommended")}
        >
          Recommended ({recommendations.length})
        </button>
        <button
          type="button"
          className={`cp-tab ${activeTab === "all" ? "active" : ""}`}
          onClick={() => setActiveTab("all")}
        >
          All Open Jobs ({allJobs.length})
        </button>
        <button
          type="button"
          className={`cp-tab ${activeTab === "applications" ? "active" : ""}`}
          onClick={() => setActiveTab("applications")}
        >
          My Applications ({applications.length})
        </button>
      </div>

      {error && <div className="resume-alert resume-alert-error">{error}</div>}
      {message && (
        <div className="resume-alert resume-alert-success">{message}</div>
      )}

      {loading ? (
        <div className="cp-card">Loading jobs and recommendations...</div>
      ) : activeTab === "recommended" ? (
        recommendations.length === 0 ? (
          <div className="cp-card">
            <h3>No recommended jobs right now</h3>
            <p className="cp-muted">
              Check All Open Jobs for additional opportunities and update your profile to improve matching.
            </p>
          </div>
        ) : (
          <div className="cp-grid-2">
            {recommendations.map((job) => renderJobCard(job, true))}
          </div>
        )
      ) : activeTab === "all" ? (
        allJobs.length === 0 ? (
          <div className="cp-card">
            <h3>No open jobs posted yet</h3>
            <p className="cp-muted">Check back soon for new openings.</p>
          </div>
        ) : (
          <div className="cp-grid-2">
            {allJobs.map((job) => renderJobCard(job, false))}
          </div>
        )
      ) : (
        <section className="cp-card">
          <h2>My Job Applications</h2>
          {applications.length === 0 ? (
            <p className="cp-muted">
              You haven&apos;t applied to any jobs yet.
            </p>
          ) : (
            <div className="cp-table-wrap">
              <table className="cp-table">
                <thead>
                  <tr>
                    <th>Job Title</th>
                    <th>Company</th>
                    <th>Status</th>
                    <th>Applied Date</th>
                    <th>Recruiter Notes</th>
                  </tr>
                </thead>
                <tbody>
                  {applications.map((app) => (
                    <tr key={app.id}>
                      <td>
                        <strong>{app.job_title || app.job_id}</strong>
                      </td>
                      <td>{app.company_name || "—"}</td>
                      <td>
                        <span className={`cp-badge ${app.status}`}>
                          {(app.status || "applied").replaceAll("_", " ")}
                        </span>
                      </td>
                      <td>
                        {app.applied_at
                          ? new Date(app.applied_at).toLocaleDateString()
                          : "—"}
                      </td>
                      <td className="cp-muted">{app.recruiter_notes || "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}

      {applyingJob && (
        <div
          className="modal-overlay"
          onClick={() => setApplyingJob(null)}
        >
          <section
            className="module-modal"
            style={{ width: "min(100%, 500px)" }}
            role="dialog"
            aria-modal="true"
            onClick={(e) => e.stopPropagation()}
          >
            <button
              className="close-button"
              onClick={() => setApplyingJob(null)}
            >
              ×
            </button>
            <p className="eyebrow">SUBMIT APPLICATION</p>
            <h2>{applyingJob.title}</h2>
            <p className="cp-muted">{applyingJob.company_name}</p>

            <Eligibility job={applyingJob} />
            {applyingJob.eligibility?.status !== "eligible" && <p className="cp-muted">You may still apply; the recruiter will review the stated requirements and your application.</p>}
            {resumes.length === 0 ? (
              <div className="resume-alert resume-alert-error">
                You must upload a resume in Resume Analysis before applying.
              </div>
            ) : (
              <form className="cp-form" onSubmit={handleApply}>
                <div className="cp-field">
                  <label htmlFor="apply-resume">Select Resume</label>
                  <select
                    id="apply-resume"
                    value={selectedResumeId}
                    onChange={(e) => setSelectedResumeId(e.target.value)}
                    required
                  >
                    {resumes.map((resume) => {
                      const rid = resume.id || resume._id;
                      return (
                        <option key={rid} value={rid}>
                          {resume.original_filename}
                        </option>
                      );
                    })}
                  </select>
                </div>

                <div className="cp-field">
                  <label htmlFor="apply-cover">Cover Letter (optional)</label>
                  <textarea
                    id="apply-cover"
                    rows={4}
                    value={coverLetter}
                    onChange={(e) => setCoverLetter(e.target.value)}
                    placeholder="Briefly explain why you're a strong fit..."
                    maxLength={3000}
                  />
                </div>

                <button
                  type="submit"
                  className="primary-button"
                  disabled={submitting}
                >
                  {submitting ? "Submitting..." : "Submit Application"}
                </button>
              </form>
            )}
          </section>
        </div>
      )}
    </div>
  );
}

export default JobRecommendations;
