import { useEffect, useState } from "react";
import api from "../api/axios";


function getErrorMessage(err, fallback) {
  const detail = err?.response?.data?.detail;

  if (typeof detail === "string") {
    return detail;
  }

  if (Array.isArray(detail)) {
    return detail
      .map((item) => item.msg || "Invalid input")
      .join("; ");
  }

  return fallback;
}

function AdminDashboard() {
  const [activeTab, setActiveTab] = useState("overview");
  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState([]);
  const [pendingRecruiters, setPendingRecruiters] = useState([]);
  const [roadmaps, setRoadmaps] = useState([]);
  const [questions, setQuestions] = useState([]);

  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  // Provision recruiter form
  const [recName, setRecName] = useState("");
  const [recEmail, setRecEmail] = useState("");
  const [recPassword, setRecPassword] = useState("");

  // Quick coding question form
  const [qTitle, setQTitle] = useState("");
  const [qDifficulty, setQDifficulty] = useState("easy");
  const [qTopics, setQTopics] = useState("Arrays, Logic");
  const [qDescription, setQDescription] = useState("");
  const [qSampleInput, setQSampleInput] = useState("2 3");
  const [qSampleOutput, setQSampleOutput] = useState("5");
  const [qHiddenInput, setQHiddenInput] = useState("10 20");
  const [qHiddenOutput, setQHiddenOutput] = useState("30");

  useEffect(() => {
    loadAdminData();
  }, []);

  
async function loadAdminData() {
  setLoading(true);
  setError("");

  try {
    const requests = [
      { name: "Platform statistics", path: "/admin/dashboard" },
      { name: "Platform users", path: "/admin/users" },
      {
        name: "Recruiter verifications",
        path: "/admin/recruiters/pending",
      },
      { name: "Company roadmaps", path: "/company-roadmaps/" },
      { name: "Coding questions", path: "/coding/questions/" },
    ];

    const results = await Promise.allSettled(
      requests.map((request) => api.get(request.path))
    );

    const [
      statsRes,
      usersRes,
      pendingRes,
      roadmapsRes,
      questionsRes,
    ] = results;

    const failures = [];

    results.forEach((result, index) => {
      if (result.status === "rejected") {
        failures.push(
          `${requests[index].name}: ${getErrorMessage(
            result.reason,
            "Request failed"
          )}`
        );
      }
    });

    setStats(
      statsRes.status === "fulfilled"
        ? statsRes.value.data
        : null
    );

    setUsers(
      usersRes.status === "fulfilled" &&
        Array.isArray(usersRes.value.data)
        ? usersRes.value.data
        : []
    );

    setPendingRecruiters(
      pendingRes.status === "fulfilled" &&
        Array.isArray(pendingRes.value.data)
        ? pendingRes.value.data
        : []
    );

    const roadmapData =
      roadmapsRes.status === "fulfilled"
        ? roadmapsRes.value.data
        : null;

    setRoadmaps(
      Array.isArray(roadmapData)
        ? roadmapData
        : Array.isArray(roadmapData?.roadmaps)
        ? roadmapData.roadmaps
        : []
    );

    setQuestions(
      questionsRes.status === "fulfilled" &&
        Array.isArray(questionsRes.value.data)
        ? questionsRes.value.data
        : []
    );

    if (failures.length > 0) {
      setError(failures.join(" | "));
    }
  } catch (err) {
    setError(
      getErrorMessage(err, "Unable to load admin console data.")
    );
  } finally {
    setLoading(false);
  }
}


  async function handleToggleUserStatus(targetUser) {
    setBusy(true);
    setError("");
    setMessage("");
    try {
      await api.patch(`/admin/users/${targetUser.id}/status`, null, {
        params: { is_active: !targetUser.is_active },
      });
      setMessage(
        `User ${targetUser.email} ${
          !targetUser.is_active ? "activated" : "deactivated"
        }.`
      );
      await loadAdminData();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to update user status."
      );
    } finally {
      setBusy(false);
    }
  }

  async function handleVerifyRecruiter(userId, status) {
    setBusy(true);
    setError("");
    setMessage("");
    try {
      await api.patch(`/admin/recruiters/${userId}/verification`, {
        status,
        admin_notes:
          status === "verified"
            ? "Verified by platform administrator."
            : "Verification declined by administrator.",
      });
      setMessage(`Recruiter marked as ${status}.`);
      await loadAdminData();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to update verification status."
      );
    } finally {
      setBusy(false);
    }
  }

  async function handleProvisionRecruiter(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setMessage("");
    try {
      await api.post("/admin/recruiters", {
        name: recName.trim(),
        email: recEmail.trim(),
        password: recPassword,
      });
      setMessage(`Recruiter account created for ${recEmail.trim()}.`);
      setRecName("");
      setRecEmail("");
      setRecPassword("");
      await loadAdminData();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to create recruiter account."
      );
    } finally {
      setBusy(false);
    }
  }

  async function handleDeactivateRoadmap(roadmapId) {
    setBusy(true);
    setError("");
    setMessage("");
    try {
      await api.delete(`/company-roadmaps/${roadmapId}`);
      setMessage("Company roadmap deactivated.");
      await loadAdminData();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to deactivate roadmap."
      );
    } finally {
      setBusy(false);
    }
  }

  async function handleCreateCodingQuestion(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setMessage("");

    const topics = qTopics
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);

    try {
      await api.post("/coding/questions/", {
        title: qTitle.trim(),
        description: qDescription.trim(),
        difficulty: qDifficulty,
        topics,
        constraints: ["Standard input/output via STDIN/STDOUT"],
        supported_languages: ["python", "java", "cpp", "c"],
        sample_test_cases: [
          {
            input: qSampleInput,
            expected_output: qSampleOutput,
            marks: 20,
          },
        ],
        hidden_test_cases: [
          {
            input: qHiddenInput,
            expected_output: qHiddenOutput,
            marks: 80,
          },
        ],
        starter_code: {},
      });

      setMessage(`Coding question "${qTitle.trim()}" created.`);
      setQTitle("");
      setQDescription("");
      await loadAdminData();
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to create coding question."
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="cp-page">
      <section className="cp-header">
        <div>
          <p className="eyebrow">PLATFORM ADMINISTRATION</p>
          <h1>Administrator Console</h1>
          <p>
            Oversee users, provision and verify recruiter accounts, manage
            company roadmaps, and maintain coding challenges.
          </p>
        </div>

        <button
          type="button"
          className="refresh-button"
          onClick={loadAdminData}
          disabled={loading}
        >
          {loading ? "Loading..." : "↻ Refresh"}
        </button>
      </section>

      <div className="cp-tabs">
        <button
          type="button"
          className={`cp-tab ${activeTab === "overview" ? "active" : ""}`}
          onClick={() => setActiveTab("overview")}
        >
          Overview &amp; Verifications ({pendingRecruiters.length})
        </button>
        <button
          type="button"
          className={`cp-tab ${activeTab === "users" ? "active" : ""}`}
          onClick={() => setActiveTab("users")}
        >
          Users ({users.length})
        </button>
        <button
          type="button"
          className={`cp-tab ${activeTab === "provision" ? "active" : ""}`}
          onClick={() => setActiveTab("provision")}
        >
          Provision Recruiter
        </button>
        <button
          type="button"
          className={`cp-tab ${activeTab === "content" ? "active" : ""}`}
          onClick={() => setActiveTab("content")}
        >
          Roadmaps &amp; Coding Bank
        </button>
      </div>

      {error && <div className="resume-alert resume-alert-error">{error}</div>}
      {message && (
        <div className="resume-alert resume-alert-success">{message}</div>
      )}

      {loading ? (
        <div className="cp-card">Loading administrator data...</div>
      ) : activeTab === "overview" ? (
        <>
          
          <section className="stats-grid" style={{ marginBottom: 22 }}>
            {[
              ["Total Users", "total_users", "👥", "purple"],
              ["Candidates", "total_candidates", "🎓", "blue"],
              ["Recruiters", "total_recruiters", "🏢", "orange"],
              ["Active Accounts", "active_users", "✅", "green"],
              ["Pending Verifications", "pending_recruiters", "⏳", "orange"],
              ["Verified Recruiters", "verified_recruiters", "🛡️", "green"],
              ["Total Job Posts", "total_jobs", "💼", "purple"],
              ["Open Jobs", "open_jobs", "📋", "blue"],
              ["Applications", "total_applications", "📨", "cyan"],
              ["Total Interviews", "total_interviews", "🎯", "purple"],
              ["Completed Interviews", "completed_interviews", "✔️", "green"],
              ["Coding Submissions", "total_coding_submissions", "💻", "blue"],
            ].map(([label, key, icon, color]) => (
              <article className="stat-card" key={key}>
                <div className={`module-icon ${color}`}>
                  {icon}
                </div>

                <div>
                  <p>{label}</p>
                  <h3>{stats?.[key] ?? "Unavailable"}</h3>
                </div>
              </article>
            ))}
          </section>


          <section className="cp-card">
            <h2>Pending Recruiter Verifications</h2>
            {pendingRecruiters.length === 0 ? (
              <p className="cp-muted">
                No pending recruiter verification requests.
              </p>
            ) : (
              <div className="cp-table-wrap">
                <table className="cp-table">
                  <thead>
                    <tr>
                      <th>Company</th>
                      <th>Designation</th>
                      <th>Contact Email</th>
                      <th>Status</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {pendingRecruiters.map((rec) => (
                      <tr key={rec.id}>
                        <td>
                          <strong>{rec.company_name}</strong>
                          <div className="cp-muted">{rec.full_name || ""} · {rec.location || "Location not supplied"}</div>
                          {rec.company_website && /^https?:\/\//i.test(rec.company_website) && (
                            <a href={rec.company_website} target="_blank" rel="noopener noreferrer">Company website</a>
                          )}
                          {rec.company_description && <p className="cp-muted">{rec.company_description}</p>}
                        </td>
                        <td>{rec.designation}</td>
                        <td>{rec.contact_email || "—"}</td>
                        <td>
                          <span className="cp-badge pending">
                            {rec.verification_status}
                          </span>
                        </td>
                        <td>
                          <div className="cp-actions">
                            <button
                              type="button"
                              className="primary-button"
                              disabled={busy}
                              onClick={() =>
                                handleVerifyRecruiter(rec.user_id, "verified")
                              }
                            >
                              Approve
                            </button>
                            <button
                              type="button"
                              className="cp-danger-btn"
                              disabled={busy}
                              onClick={() =>
                                handleVerifyRecruiter(rec.user_id, "rejected")
                              }
                            >
                              Reject
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </>
      ) : activeTab === "users" ? (
        <section className="cp-card">
          <h2>Platform Users</h2>
          <div className="cp-table-wrap">
            <table className="cp-table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Role</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {users.map((u) => (
                  <tr key={u.id}>
                    <td>
                      <strong>{u.full_name || "—"}</strong>
                    </td>
                    <td>{u.email}</td>
                    <td>
                      <span className="cp-badge">{u.role}</span>
                    </td>
                    <td>
                      <span
                        className={`cp-badge ${
                          u.is_active ? "good" : "bad"
                        }`}
                      >
                        {u.is_active ? "Active" : "Inactive"}
                      </span>
                    </td>
                    <td>
                      <button
                        type="button"
                        className={
                          u.is_active ? "cp-danger-btn" : "cp-secondary-btn"
                        }
                        disabled={busy}
                        onClick={() => handleToggleUserStatus(u)}
                      >
                        {u.is_active ? "Deactivate" : "Activate"}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      ) : activeTab === "provision" ? (
        <section className="cp-card">
          <h2>Provision Recruiter Account</h2>
          <p className="cp-muted">
            Create a recruiter login securely. The recruiter can then sign in
            and submit their company profile for verification.
          </p>

          <form className="cp-form" onSubmit={handleProvisionRecruiter}>
            <div className="cp-grid-3">
              <div className="cp-field">
                <label htmlFor="prov-name">Full Name</label>
                <input
                  id="prov-name"
                  value={recName}
                  onChange={(e) => setRecName(e.target.value)}
                  minLength={2}
                  maxLength={100}
                  required
                />
              </div>
              <div className="cp-field">
                <label htmlFor="prov-email">Work Email</label>
                <input
                  id="prov-email"
                  type="email"
                  value={recEmail}
                  onChange={(e) => setRecEmail(e.target.value)}
                  required
                />
              </div>
              <div className="cp-field">
                <label htmlFor="prov-pass">Temporary Password</label>
                <input
                  id="prov-pass"
                  type="password"
                  value={recPassword}
                  onChange={(e) => setRecPassword(e.target.value)}
                  minLength={8}
                  maxLength={128}
                  required
                />
              </div>
            </div>
            <div>
              <button
                type="submit"
                className="primary-button"
                disabled={busy}
              >
                {busy ? "Creating..." : "Create Recruiter Account"}
              </button>
            </div>
          </form>
        </section>
      ) : (
        <div className="cp-grid-2">
          <section className="cp-card">
            <h2>Active Company Roadmaps ({roadmaps.length})</h2>
            {roadmaps.length === 0 ? (
              <p className="cp-muted">No active company roadmaps found.</p>
            ) : (
              <div style={{ display: "grid", gap: 10 }}>
                {roadmaps.map((rm) => (
                  <div className="cp-subbox cp-row-between" key={rm.id}>
                    <div>
                      <strong>
                        {rm.company_name} — {rm.role_title}
                      </strong>
                      <div className="cp-muted">
                        {rm.difficulty} · {rm.duration_weeks} weeks ·{" "}
                        {rm.phases?.length || 0} phases
                      </div>
                    </div>
                    <button
                      type="button"
                      className="cp-danger-btn"
                      disabled={busy}
                      onClick={() => handleDeactivateRoadmap(rm.id)}
                    >
                      Deactivate
                    </button>
                  </div>
                ))}
              </div>
            )}
          </section>

          <section className="cp-card">
            <h2>Add Coding Practice Question ({questions.length} existing)</h2>
            <form className="cp-form" onSubmit={handleCreateCodingQuestion}>
              <div className="cp-form-grid">
                <div className="cp-field">
                  <label htmlFor="cq-title">Title</label>
                  <input
                    id="cq-title"
                    value={qTitle}
                    onChange={(e) => setQTitle(e.target.value)}
                    placeholder="Sum of Two Numbers"
                    required
                  />
                </div>
                <div className="cp-field">
                  <label htmlFor="cq-diff">Difficulty</label>
                  <select
                    id="cq-diff"
                    value={qDifficulty}
                    onChange={(e) => setQDifficulty(e.target.value)}
                  >
                    <option value="easy">Easy</option>
                    <option value="medium">Medium</option>
                    <option value="hard">Hard</option>
                  </select>
                </div>
              </div>

              <div className="cp-field">
                <label htmlFor="cq-topics">Topics (comma-separated)</label>
                <input
                  id="cq-topics"
                  value={qTopics}
                  onChange={(e) => setQTopics(e.target.value)}
                />
              </div>

              <div className="cp-field">
                <label htmlFor="cq-desc">Problem Description</label>
                <textarea
                  id="cq-desc"
                  rows={3}
                  value={qDescription}
                  onChange={(e) => setQDescription(e.target.value)}
                  placeholder="Read two integers from STDIN and print their sum..."
                  required
                />
              </div>

              <div className="cp-form-grid">
                <div className="cp-field">
                  <label htmlFor="cq-si">Sample Input</label>
                  <input
                    id="cq-si"
                    value={qSampleInput}
                    onChange={(e) => setQSampleInput(e.target.value)}
                    required
                  />
                </div>
                <div className="cp-field">
                  <label htmlFor="cq-so">Sample Expected Output</label>
                  <input
                    id="cq-so"
                    value={qSampleOutput}
                    onChange={(e) => setQSampleOutput(e.target.value)}
                    required
                  />
                </div>
                <div className="cp-field">
                  <label htmlFor="cq-hi">Hidden Test Input</label>
                  <input
                    id="cq-hi"
                    value={qHiddenInput}
                    onChange={(e) => setQHiddenInput(e.target.value)}
                    required
                  />
                </div>
                <div className="cp-field">
                  <label htmlFor="cq-ho">Hidden Expected Output</label>
                  <input
                    id="cq-ho"
                    value={qHiddenOutput}
                    onChange={(e) => setQHiddenOutput(e.target.value)}
                    required
                  />
                </div>
              </div>

              <div>
                <button
                  type="submit"
                  className="primary-button"
                  disabled={busy}
                >
                  {busy ? "Adding..." : "Create Coding Question"}
                </button>
              </div>
            </form>
          </section>
        </div>
      )}
    </div>
  );
}

export default AdminDashboard;
