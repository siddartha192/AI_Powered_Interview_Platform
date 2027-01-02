import { useEffect, useState } from "react";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";

const APPLICATION_STATUSES = [
  "applied",
  "under_review",
  "shortlisted",
  "rejected",
  "interview_scheduled",
  "hired",
];

function RecruiterDashboard() {
  const { user } = useAuth();

  const [activeTab, setActiveTab] = useState("overview");
  const [profile, setProfile] = useState(null);
  const [profileMissing, setProfileMissing] = useState(false);

  const [dashboard, setDashboard] = useState(null);
  const [jobs, setJobs] = useState([]);
  const [selectedJob, setSelectedJob] = useState(null);
  const [statusFilter, setStatusFilter] = useState("");
  const [applicants, setApplicants] = useState([]);
  const [candidateDetail, setCandidateDetail] = useState(null);

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  // Recruiter profile form
  const [fullName, setFullName] = useState(user?.name || "");
  const [companyName, setCompanyName] = useState("");
  const [designation, setDesignation] = useState("");
  const [companyWebsite, setCompanyWebsite] = useState("");
  const [companyDescription, setCompanyDescription] = useState("");
  const [location, setLocation] = useState("");
  const [contactEmail, setContactEmail] = useState(user?.email || "");

  // New job form
  const [editingJob, setEditingJob] = useState(null);
  const [jobTitle, setJobTitle] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [jobSkills, setJobSkills] = useState("");
  const [preferredSkills, setPreferredSkills] = useState("");
  const [degrees, setDegrees] = useState("");
  const [branches, setBranches] = useState("");
  const [graduationYears, setGraduationYears] = useState("");
  const [minCgpa, setMinCgpa] = useState("");
  const [expMin, setExpMin] = useState(0);
  const [expMax, setExpMax] = useState("");
  const [salaryMin, setSalaryMin] = useState("");
  const [salaryMax, setSalaryMax] = useState("");
  const [employmentType, setEmploymentType] = useState("Full-time");
  const [jobLocation, setJobLocation] = useState("Hyderabad / Hybrid");
  const [deadline, setDeadline] = useState("");

  // Application status update form
  const [nextStatus, setNextStatus] = useState("under_review");
  const [recruiterNotes, setRecruiterNotes] = useState("");

  useEffect(() => {
    loadRecruiterWorkspace();
  }, []);

  async function loadRecruiterWorkspace() {
    setLoading(true);
    setError("");
    try {
      const profileRes = await api.get("/recruiter/profile");
      const prof = profileRes.data;
      setProfile(prof);
      setProfileMissing(false);
      setFullName(prof.full_name || "");
      setCompanyName(prof.company_name || "");
      setDesignation(prof.designation || "");
      setCompanyWebsite(prof.company_website || "");
      setCompanyDescription(prof.company_description || "");
      setLocation(prof.location || "");
      setContactEmail(prof.contact_email || "");

      if (prof.verification_status === "verified") {
        const [dashRes, jobsRes] = await Promise.all([
          api.get("/recruiter/dashboard/"),
          api.get("/jobs/my"),
        ]);
        setDashboard(dashRes.data);
        setJobs(Array.isArray(jobsRes.data) ? jobsRes.data : []);
      } else {
        setDashboard(null);
        setJobs([]);
        setApplicants([]);
        setCandidateDetail(null);
        setSelectedJob(null);
        setActiveTab("profile");
      }
    } catch (err) {
      if (err.response?.status === 404) {
        setProfile(null);
        setProfileMissing(true);
        setActiveTab("profile");
      } else {
        setError(
          err.response?.data?.detail || "Unable to load recruiter workspace."
        );
      }
    } finally {
      setLoading(false);
    }
  }

  async function handleSaveProfile(event) {
    event.preventDefault();
    setSaving(true);
    setError("");
    setMessage("");

    const payload = {
      full_name: fullName.trim(),
      company_name: companyName.trim(),
      designation: designation.trim(),
      company_website: companyWebsite.trim() || null,
      company_description: companyDescription.trim() || null,
      location: location.trim() || null,
      contact_email: contactEmail.trim() || null,
    };

    try {
      if (profileMissing) {
        await api.post("/recruiter/profile", payload);
        setMessage(
          "Recruiter profile submitted for administrator verification."
        );
      } else {
        await api.put("/recruiter/profile", payload);
        setMessage(
          "Recruiter profile updated and submitted for verification."
        );
      }
      await loadRecruiterWorkspace();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to save recruiter profile."
      );
    } finally {
      setSaving(false);
    }
  }

  async function handleCreateJob(event) {
    event.preventDefault();
    const requiredSkills = jobSkills
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);

    if (requiredSkills.length === 0) {
      setError("Enter at least one required skill.");
      return;
    }

    const commaList = (value) => value.split(",").map((s) => s.trim()).filter(Boolean);
    const yearTokens = commaList(graduationYears);
    if (yearTokens.some((year) => !/^\d{4}$/.test(year) || Number(year) < 1900 || Number(year) > 2100)) {
      setError("Enter valid four-digit graduation years, separated by commas.");
      return;
    }
    setSaving(true);
    setError("");
    setMessage("");

    try {
      const payload = {
        title: jobTitle.trim(),
        description: jobDescription.trim(),
        required_skills: requiredSkills,
        preferred_skills: commaList(preferredSkills),
        eligible_degrees: commaList(degrees),
        eligible_branches: commaList(branches),
        graduation_years: yearTokens.map(Number),
        minimum_cgpa: minCgpa === "" ? null : Number(minCgpa),
        experience_min: Number(expMin) || 0,
        experience_max: expMax !== "" ? Number(expMax) : null,
        salary_min: salaryMin !== "" ? Number(salaryMin) : null,
        salary_max: salaryMax !== "" ? Number(salaryMax) : null,
        employment_type: employmentType,
        location: jobLocation.trim(),
        application_deadline: deadline || null,
      };
      if (editingJob) {
        await api.put(`/jobs/${editingJob._id}`, payload);
      } else {
        await api.post("/jobs/", payload);
      }

      setMessage(editingJob ? "Job posting updated." : "Job posting published successfully!");
      setEditingJob(null);
      setJobTitle("");
      setJobDescription("");
      setJobSkills("");
      setPreferredSkills("");
      setDegrees("");
      setBranches("");
      setGraduationYears("");
      setMinCgpa("");
      setDeadline("");
      setActiveTab("jobs");
      await loadRecruiterWorkspace();
    } catch (err) {
      setError(err.response?.data?.detail || "Unable to publish job.");
    } finally {
      setSaving(false);
    }
  }

  function openJobForm(job = null) {
    setEditingJob(job);
    setJobTitle(job?.title || "");
    setJobDescription(job?.description || "");
    setJobSkills((job?.required_skills || []).join(", "));
    setPreferredSkills((job?.preferred_skills || []).join(", "));
    setDegrees((job?.eligible_degrees || []).join(", "));
    setBranches((job?.eligible_branches || []).join(", "));
    setGraduationYears((job?.graduation_years || []).join(", "));
    setMinCgpa(job?.minimum_cgpa ?? "");
    setExpMin(job?.experience_min ?? 0);
    setExpMax(job?.experience_max ?? "");
    setSalaryMin(job?.salary_min ?? "");
    setSalaryMax(job?.salary_max ?? "");
    setEmploymentType(job?.employment_type || "Full-time");
    setJobLocation(job?.location || "");
    setDeadline(job?.application_deadline ? String(job.application_deadline).slice(0, 10) : "");
    setActiveTab("post");
  }

  async function toggleJobStatus(job) {
    const next = job.status === "open" ? "closed" : "open";
    setError("");
    setMessage("");
    try {
      await api.put(`/jobs/${job._id}`, { status: next });
      setMessage(`Job "${job.title}" marked as ${next}.`);
      await loadRecruiterWorkspace();
    } catch (err) {
      setError(err.response?.data?.detail || "Unable to update job status.");
    }
  }

  async function loadJobApplicants(job, filterStatus = statusFilter) {
    setSelectedJob(job);
    setCandidateDetail(null);
    setError("");
    try {
      const params = {};
      if (filterStatus) params.status = filterStatus;
      const res = await api.get(`/recruiter/candidates/job/${job._id}`, {
        params,
      });
      setApplicants(Array.isArray(res.data) ? res.data : []);
      setActiveTab("applicants");
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to load applicants for this job."
      );
    }
  }

  async function openCandidateDetail(applicationId) {
    setError("");
    try {
      const res = await api.get(
        `/recruiter/candidates/application/${applicationId}`
      );
      setCandidateDetail(res.data);
      setNextStatus(res.data.application?.status || "under_review");
      setRecruiterNotes("");
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to load candidate details."
      );
    }
  }

  async function handleDownloadResume(applicationId, filename) {
    try {
      const res = await api.get(
        `/recruiter/candidates/application/${applicationId}/resume`,
        { responseType: "blob" }
      );
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", filename || "candidate-resume.pdf");
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to download candidate resume."
      );
    }
  }

  async function handleUpdateApplicationStatus(event) {
    event.preventDefault();
    if (!candidateDetail?.application?.id) return;

    setSaving(true);
    setError("");
    setMessage("");
    try {
      await api.patch(
        `/applications/${candidateDetail.application.id}/status`,
        {
          status: nextStatus,
          recruiter_notes: recruiterNotes.trim() || null,
        }
      );
      setMessage("Application status updated and candidate notified.");
      if (selectedJob) {
        await loadJobApplicants(selectedJob, statusFilter);
      }
      await openCandidateDetail(candidateDetail.application.id);
      await loadRecruiterWorkspace();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to update application status."
      );
    } finally {
      setSaving(false);
    }
  }

  const isVerified = profile?.verification_status === "verified";

  return (
    <div className="cp-page">
      <section className="cp-header">
        <div>
          <p className="eyebrow">RECRUITER WORKSPACE</p>
          <h1>
            {profile?.company_name
              ? `${profile.company_name} Recruitment`
              : "Recruiter Dashboard"}
          </h1>
          <p>
            Manage your company profile, publish job openings, review candidate
            resumes and skill profiles, and track hiring pipelines.
          </p>
        </div>

        <div className="cp-actions">
          {profile && (
            <span className={`cp-badge ${profile.verification_status}`}>
              Verification: {profile.verification_status}
            </span>
          )}
          <button
            type="button"
            className="refresh-button"
            onClick={loadRecruiterWorkspace}
            disabled={loading}
          >
            {loading ? "Loading..." : "↻ Refresh"}
          </button>
        </div>
      </section>

      {!loading && !isVerified && (
        <div
          className={`resume-alert ${
            profile?.verification_status === "rejected"
              ? "resume-alert-error"
              : ""
          }`}
          style={{
            background:
              profile?.verification_status === "rejected"
                ? "#fff0f0"
                : "#fff8e8",
            color:
              profile?.verification_status === "rejected"
                ? "#b91c1c"
                : "#92400e",
            marginBottom: 18,
          }}
        >
          {profileMissing
            ? "Complete and submit your recruiter profile below to request administrator verification."
            : profile?.verification_status === "rejected"
            ? "Your verification request was rejected. Update your recruiter profile details to resubmit."
            : "Your recruiter profile is pending administrator verification. Job posting and candidate review unlock once verified."}
          {profile?.verification_status === "rejected" && profile?.admin_notes && <p>Administrator note: {profile.admin_notes}</p>}
        </div>
      )}

      <div className="cp-tabs">
        {isVerified && (
          <>
            <button
              type="button"
              className={`cp-tab ${activeTab === "overview" ? "active" : ""}`}
              onClick={() => setActiveTab("overview")}
            >
              Overview
            </button>
            <button
              type="button"
              className={`cp-tab ${activeTab === "jobs" ? "active" : ""}`}
              onClick={() => setActiveTab("jobs")}
            >
              My Jobs ({jobs.length})
            </button>
            <button
              type="button"
              className={`cp-tab ${activeTab === "post" ? "active" : ""}`}
              onClick={() => openJobForm()}
            >
              + Post Job
            </button>
            {selectedJob && (
              <button
                type="button"
                className={`cp-tab ${
                  activeTab === "applicants" ? "active" : ""
                }`}
                onClick={() => setActiveTab("applicants")}
              >
                Applicants ({applicants.length})
              </button>
            )}
          </>
        )}
        <button
          type="button"
          className={`cp-tab ${activeTab === "profile" ? "active" : ""}`}
          onClick={() => setActiveTab("profile")}
        >
          Recruiter Profile
        </button>
      </div>

      {error && <div className="resume-alert resume-alert-error">{error}</div>}
      {message && (
        <div className="resume-alert resume-alert-success">{message}</div>
      )}

      {loading ? (
        <div className="cp-card">Loading recruiter workspace...</div>
      ) : activeTab === "overview" && isVerified ? (
        <>
          <section className="stats-grid" style={{ marginBottom: 22 }}>
            <article className="stat-card">
              <div className="module-icon purple">💼</div>
              <div>
                <p>Total Jobs</p>
                <h3>{dashboard?.total_jobs ?? 0}</h3>
              </div>
            </article>
            <article className="stat-card">
              <div className="module-icon green">🟢</div>
              <div>
                <p>Open Jobs</p>
                <h3>{dashboard?.open_jobs ?? 0}</h3>
              </div>
            </article>
            <article className="stat-card">
              <div className="module-icon orange">🔒</div>
              <div>
                <p>Closed Jobs</p>
                <h3>{dashboard?.closed_jobs ?? 0}</h3>
              </div>
            </article>
            <article className="stat-card">
              <div className="module-icon blue">📨</div>
              <div>
                <p>Total Applications</p>
                <h3>{dashboard?.total_applications ?? 0}</h3>
              </div>
            </article>
          </section>

          <section className="cp-card">
            <h2>Pipeline Breakdown</h2>
            <div className="application-status-grid">
              {Object.entries(
                dashboard?.application_status_counts || {}
              ).map(([status, count]) => (
                <div className="application-status" key={status}>
                  <span>{status.replaceAll("_", " ")}</span>
                  <strong>{count}</strong>
                </div>
              ))}
            </div>
          </section>

          <section className="cp-card">
            <h2>Recent Applications</h2>
            {!dashboard?.recent_applications?.length ? (
              <p className="cp-muted">No applications received yet.</p>
            ) : (
              <div className="cp-table-wrap">
                <table className="cp-table">
                  <thead>
                    <tr>
                      <th>Candidate</th>
                      <th>Job</th>
                      <th>Status</th>
                      <th>Applied</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {dashboard.recent_applications.map((item) => (
                      <tr key={item.application_id}>
                        <td>
                          <strong>
                            {item.candidate_name || item.candidate_id}
                          </strong>
                          {item.candidate_email && (
                            <div className="cp-muted">
                              {item.candidate_email}
                            </div>
                          )}
                        </td>
                        <td>{item.job_title || item.job_id}</td>
                        <td>
                          <span className={`cp-badge ${item.status}`}>
                            {item.status.replaceAll("_", " ")}
                          </span>
                        </td>
                        <td>
                          {item.applied_at
                            ? new Date(item.applied_at).toLocaleDateString()
                            : "—"}
                        </td>
                        <td>
                          <button
                            type="button"
                            className="cp-secondary-btn"
                            onClick={() => {
                              setActiveTab("applicants");
                              openCandidateDetail(item.application_id);
                            }}
                          >
                            Review
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </>
      ) : activeTab === "jobs" && isVerified ? (
        <section className="cp-card">
          <h2>My Job Postings</h2>
          {jobs.length === 0 ? (
            <p className="cp-muted">
              You haven&apos;t posted any jobs yet. Click &quot;+ Post Job&quot;
              to create your first listing.
            </p>
          ) : (
            <div className="cp-grid-2">
              {jobs.map((job) => (
                <article className="cp-item-card" key={job._id}>
                  <div className="cp-row-between">
                    <span className={`cp-badge ${job.status}`}>
                      {job.status}
                    </span>
                    <span className="cp-muted">{job.location}</span>
                  </div>
                  <h3 style={{ margin: "4px 0" }}>{job.title}</h3>
                  <p className="cp-muted" style={{ margin: 0 }}>
                    {job.description?.slice(0, 140)}
                    {(job.description?.length || 0) > 140 ? "..." : ""}
                  </p>
                  <div className="skill-tags">
                    {(job.required_skills || []).map((s) => (
                      <span key={s}>{s}</span>
                    ))}
                  </div>
                  <div className="cp-muted">
                    {job.eligible_degrees?.length > 0 && <div>Degrees: {job.eligible_degrees.join(", ")}</div>}
                    {job.eligible_branches?.length > 0 && <div>Branches: {job.eligible_branches.join(", ")}</div>}
                    {job.graduation_years?.length > 0 && <div>Graduation: {job.graduation_years.join(", ")}</div>}
                    {job.minimum_cgpa != null && <div>Minimum CGPA: {job.minimum_cgpa}/10</div>}
                    {job.preferred_skills?.length > 0 && <div>Preferred: {job.preferred_skills.join(", ")}</div>}
                  </div>
                  <div className="cp-row-between" style={{ marginTop: "auto" }}>
                    <button
                      type="button"
                      className="primary-button"
                      onClick={() => loadJobApplicants(job, "")}
                    >
                      View Applicants
                    </button>
                    <button type="button" className="cp-secondary-btn" onClick={() => openJobForm(job)}>
                      Edit Job
                    </button>
                    <button
                      type="button"
                      className="cp-secondary-btn"
                      onClick={() => toggleJobStatus(job)}
                    >
                      {job.status === "open" ? "Close Job" : "Reopen Job"}
                    </button>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>
      ) : activeTab === "post" && isVerified ? (
        <section className="cp-card">
          <h2>{editingJob ? "Edit Job Posting" : "Publish a New Job"}</h2>
          <form className="cp-form" onSubmit={handleCreateJob}>
            <div className="cp-form-grid">
              <div className="cp-field">
                <label htmlFor="job-title">Job Title</label>
                <input
                  id="job-title"
                  value={jobTitle}
                  onChange={(e) => setJobTitle(e.target.value)}
                  placeholder="e.g. Junior Software Engineer"
                  minLength={3}
                  maxLength={150}
                  required
                />
              </div>
              <div className="cp-field">
                <label htmlFor="job-location">Location</label>
                <input
                  id="job-location"
                  value={jobLocation}
                  onChange={(e) => setJobLocation(e.target.value)}
                  placeholder="Bengaluru / Remote"
                  required
                />
              </div>
              <div className="cp-field">
                <label htmlFor="job-type">Employment Type</label>
                <select
                  id="job-type"
                  value={employmentType}
                  onChange={(e) => setEmploymentType(e.target.value)}
                >
                  <option value="Full-time">Full-time</option>
                  <option value="Internship">Internship</option>
                  <option value="Contract">Contract</option>
                  <option value="Part-time">Part-time</option>
                </select>
              </div>
              <div className="cp-field">
                <label htmlFor="job-skills">
                  Required Skills (comma-separated)
                </label>
                <input
                  id="job-skills"
                  value={jobSkills}
                  onChange={(e) => setJobSkills(e.target.value)}
                  placeholder="Python, FastAPI, MongoDB, React"
                  required
                />
              </div>
              <div className="cp-field">
                <label htmlFor="preferred-skills">Preferred Skills (optional, comma-separated)</label>
                <input id="preferred-skills" value={preferredSkills}
                  onChange={(e) => setPreferredSkills(e.target.value)} placeholder="Docker, Git" />
              </div>
              <div className="cp-field">
                <label htmlFor="eligible-degrees">Eligible Degrees (optional, comma-separated)</label>
                <input id="eligible-degrees" value={degrees}
                  onChange={(e) => setDegrees(e.target.value)} placeholder="B.Tech, B.E." />
              </div>
              <div className="cp-field">
                <label htmlFor="eligible-branches">Eligible Branches (optional, comma-separated)</label>
                <input id="eligible-branches" value={branches}
                  onChange={(e) => setBranches(e.target.value)} placeholder="CSE, IT, ECE" />
              </div>
              <div className="cp-field">
                <label htmlFor="graduation-years">Eligible Graduation Years (optional)</label>
                <input id="graduation-years" value={graduationYears}
                  onChange={(e) => setGraduationYears(e.target.value)} placeholder="2027, 2028" />
              </div>
              <div className="cp-field">
                <label htmlFor="min-cgpa">Minimum CGPA out of 10 (optional)</label>
                <input id="min-cgpa" type="number" min={0} max={10} step={0.01}
                  value={minCgpa} onChange={(e) => setMinCgpa(e.target.value)} placeholder="7.5" />
              </div>
              <div className="cp-field">
                <label htmlFor="exp-min">Min Experience (years)</label>
                <input
                  id="exp-min"
                  type="number"
                  min={0}
                  step={0.5}
                  value={expMin}
                  onChange={(e) => setExpMin(e.target.value)}
                />
              </div>
              <div className="cp-field">
                <label htmlFor="exp-max">Max Experience (years)</label>
                <input
                  id="exp-max"
                  type="number"
                  min={0}
                  step={0.5}
                  value={expMax}
                  onChange={(e) => setExpMax(e.target.value)}
                />
              </div>
              <div className="cp-field">
                <label htmlFor="sal-min">Min Salary (optional)</label>
                <input
                  id="sal-min"
                  type="number"
                  min={0}
                  value={salaryMin}
                  onChange={(e) => setSalaryMin(e.target.value)}
                  placeholder="500000"
                />
              </div>
              <div className="cp-field">
                <label htmlFor="sal-max">Max Salary (optional)</label>
                <input
                  id="sal-max"
                  type="number"
                  min={0}
                  value={salaryMax}
                  onChange={(e) => setSalaryMax(e.target.value)}
                  placeholder="900000"
                />
              </div>
              <div className="cp-field">
                <label htmlFor="job-deadline">
                  Application Deadline (optional)
                </label>
                <input
                  id="job-deadline"
                  type="date"
                  value={deadline}
                  onChange={(e) => setDeadline(e.target.value)}
                />
              </div>
            </div>

            <div className="cp-field">
              <label htmlFor="job-desc">Job Description</label>
              <textarea
                id="job-desc"
                rows={5}
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                placeholder="Describe responsibilities, tech stack, and qualifications (min 20 chars)..."
                minLength={20}
                required
              />
            </div>

            <div>
              <button
                type="submit"
                className="primary-button"
                disabled={saving}
              >
                {saving ? "Saving..." : editingJob ? "Save Changes" : "Publish Job"}
              </button>
            </div>
          </form>
        </section>
      ) : activeTab === "applicants" && isVerified ? (
        <div className="cp-grid-2">
          <section className="cp-card">
            <div className="cp-row-between">
              <div>
                <h2>Applicants</h2>
                <p className="cp-muted">
                  {selectedJob
                    ? `${selectedJob.title} (${selectedJob.company_name})`
                    : "Selected application"}
                </p>
              </div>
              {selectedJob && (
                <select
                  aria-label="Filter applicants by status"
                  value={statusFilter}
                  onChange={(e) => {
                    setStatusFilter(e.target.value);
                    loadJobApplicants(selectedJob, e.target.value);
                  }}
                >
                  <option value="">All Statuses</option>
                  {APPLICATION_STATUSES.map((st) => (
                    <option key={st} value={st}>
                      {st.replaceAll("_", " ")}
                    </option>
                  ))}
                </select>
              )}
            </div>

            {applicants.length === 0 ? (
              <p className="cp-muted">
                No applicants match this filter for the selected job.
              </p>
            ) : (
              <div style={{ display: "grid", gap: 10 }}>
                {applicants.map((app) => (
                  <div className="cp-subbox cp-row-between" key={app.application_id}>
                    <div>
                      <strong>{app.candidate_name || app.candidate_id}</strong>
                      <div className="cp-muted">{app.candidate_email}</div>
                      <span
                        className={`cp-badge ${app.status}`}
                        style={{ marginTop: 6 }}
                      >
                        {app.status.replaceAll("_", " ")}
                      </span>
                    </div>
                    <button
                      type="button"
                      className="cp-secondary-btn"
                      onClick={() => openCandidateDetail(app.application_id)}
                    >
                      Inspect
                    </button>
                  </div>
                ))}
              </div>
            )}
          </section>

          <section className="cp-card">
            <h2>Candidate Evaluation &amp; Decision</h2>
            {!candidateDetail ? (
              <p className="cp-muted">
                Select an applicant to view their parsed resume, skill profile,
                and update their application status.
              </p>
            ) : (
              <>
                <div className="cp-subbox">
                  <strong>{candidateDetail.candidate?.name}</strong>
                  <div className="cp-muted">
                    {candidateDetail.candidate?.email}
                  </div>
                  <p className="cp-muted" style={{ marginTop: 8 }}>
                    Job: {candidateDetail.job?.title} · Current status:{" "}
                    <span
                      className={`cp-badge ${candidateDetail.application?.status}`}
                    >
                      {candidateDetail.application?.status?.replaceAll(
                        "_",
                        " "
                      )}
                    </span>
                  </p>
                  {candidateDetail.application?.cover_letter && (
                    <p className="cp-muted">
                      <strong>Cover Letter:</strong>{" "}
                      {candidateDetail.application.cover_letter}
                    </p>
                  )}
                </div>

                {candidateDetail.application?.eligibility_snapshot && (
                  <div className="cp-subbox">
                    <h3>Eligibility at application time</h3>
                    <p className="cp-muted">{candidateDetail.application.eligibility_snapshot.summary}</p>
                    {(candidateDetail.application.eligibility_snapshot.checks || []).map((check) => (
                      <div className="cp-row-between" key={check.field}>
                        <span>{check.field.replaceAll("_", " ")}: {check.candidate_value ?? "Not provided"}</span>
                        <span className={`cp-badge ${check.status === "met" ? "good" : check.status === "unknown" ? "warn" : "bad"}`}>
                          {check.status.replaceAll("_", " ")}
                        </span>
                      </div>
                    ))}
                    <p className="cp-muted">Based on candidate-reported information, not credential verification. Review manually before deciding.</p>
                  </div>
                )}

                {candidateDetail.resume && (
                  <div className="cp-subbox cp-row-between">
                    <div>
                      <strong>Resume File</strong>
                      <div className="cp-muted">
                        {candidateDetail.resume.filename || "Resume"}
                      </div>
                    </div>
                    <button
                      type="button"
                      className="cp-secondary-btn"
                      onClick={() =>
                        handleDownloadResume(
                          candidateDetail.application.id,
                          candidateDetail.resume.filename
                        )
                      }
                    >
                      Download Resume
                    </button>
                  </div>
                )}

                {candidateDetail.parsed_resume?.skills?.length > 0 && (
                  <div style={{ marginBottom: 14 }}>
                    <h3>Parsed Resume Skills</h3>
                    <div className="skill-tags">
                      {candidateDetail.parsed_resume.skills.map((skill) => (
                        <span key={skill}>{skill}</span>
                      ))}
                    </div>
                  </div>
                )}

                {candidateDetail.skill_profile && (
                  <div className="cp-subbox">
                    <strong>
                      Platform Skill Score:{" "}
                      {candidateDetail.skill_profile.overall_score != null
                        ? `${candidateDetail.skill_profile.overall_score}%`
                        : "Not yet assessed"}
                    </strong>
                    <div className="skill-tags" style={{ marginTop: 8 }}>
                      {(candidateDetail.skill_profile.skills || [])
                        .slice(0, 10)
                        .map((sk) => (
                          <span key={sk.skill_name}>
                            {sk.skill_name}
                            {sk.score != null ? ` (${sk.score}%)` : ""}
                          </span>
                        ))}
                    </div>
                  </div>
                )}

                <form
                  className="cp-form"
                  onSubmit={handleUpdateApplicationStatus}
                  style={{ marginTop: 14 }}
                >
                  <div className="cp-field">
                    <label htmlFor="app-status">Update Status</label>
                    <select
                      id="app-status"
                      value={nextStatus}
                      onChange={(e) => setNextStatus(e.target.value)}
                    >
                      {APPLICATION_STATUSES.map((st) => (
                        <option key={st} value={st}>
                          {st.replaceAll("_", " ")}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="cp-field">
                    <label htmlFor="app-notes">Recruiter Notes</label>
                    <textarea
                      id="app-notes"
                      rows={3}
                      value={recruiterNotes}
                      onChange={(e) => setRecruiterNotes(e.target.value)}
                      placeholder="Optional interview schedule or feedback notes..."
                      maxLength={1000}
                    />
                  </div>

                  <button
                    type="submit"
                    className="primary-button"
                    disabled={saving}
                  >
                    {saving ? "Updating..." : "Update Application Status"}
                  </button>
                </form>
              </>
            )}
          </section>
        </div>
      ) : (
        <section className="cp-card">
          <h2>
            {profileMissing
              ? "Create Recruiter Profile"
              : "Update Recruiter Profile"}
          </h2>
          <p className="cp-muted">
            Note: Submitting or updating your profile sets verification status
            to pending until reviewed by an administrator.
          </p>

          <form className="cp-form" onSubmit={handleSaveProfile}>
            <div className="cp-form-grid">
              <div className="cp-field">
                <label htmlFor="rec-name">Full Name</label>
                <input
                  id="rec-name"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  minLength={2}
                  maxLength={100}
                  required
                />
              </div>
              <div className="cp-field">
                <label htmlFor="rec-company">Company Name</label>
                <input
                  id="rec-company"
                  value={companyName}
                  onChange={(e) => setCompanyName(e.target.value)}
                  minLength={2}
                  maxLength={150}
                  required
                />
              </div>
              <div className="cp-field">
                <label htmlFor="rec-designation">Designation</label>
                <input
                  id="rec-designation"
                  value={designation}
                  onChange={(e) => setDesignation(e.target.value)}
                  placeholder="Technical Recruiter / HR Lead"
                  minLength={2}
                  maxLength={100}
                  required
                />
              </div>
              <div className="cp-field">
                <label htmlFor="rec-email">Contact Email</label>
                <input
                  id="rec-email"
                  type="email"
                  value={contactEmail}
                  onChange={(e) => setContactEmail(e.target.value)}
                />
              </div>
              <div className="cp-field">
                <label htmlFor="rec-website">Company Website (https://...)</label>
                <input
                  id="rec-website"
                  type="url"
                  value={companyWebsite}
                  onChange={(e) => setCompanyWebsite(e.target.value)}
                  placeholder="https://company.com"
                />
              </div>
              <div className="cp-field">
                <label htmlFor="rec-location">Company Location</label>
                <input
                  id="rec-location"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  placeholder="Hyderabad, India"
                />
              </div>
            </div>

            <div className="cp-field">
              <label htmlFor="rec-desc">Company Description</label>
              <textarea
                id="rec-desc"
                rows={4}
                value={companyDescription}
                onChange={(e) => setCompanyDescription(e.target.value)}
                placeholder="Briefly describe your company and hiring focus..."
              />
            </div>

            <div>
              <button
                type="submit"
                className="primary-button"
                disabled={saving}
              >
                {saving
                  ? "Saving..."
                  : profileMissing
                  ? "Submit for Verification"
                  : "Save Recruiter Profile"}
              </button>
            </div>
          </form>
        </section>
      )}
    </div>
  );
}

export default RecruiterDashboard;
