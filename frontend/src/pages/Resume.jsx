
import { useEffect, useState } from "react";
import api from "../api/axios";

function Resume() {
  // Resume upload and list states
  const [file, setFile] = useState(null);
  const [resumes, setResumes] = useState([]);
  const [selectedResumeId, setSelectedResumeId] = useState("");

  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [busyAction, setBusyAction] = useState("");

  // Messages
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  // Resume parsing and evaluation results
  const [parsedResume, setParsedResume] = useState(null);
  const [evaluation, setEvaluation] = useState(null);
  const [analysis, setAnalysis] = useState(null);

  // Job-specific ATS analysis form
  const [jobTitle, setJobTitle] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [requiredSkills, setRequiredSkills] = useState("");

  const selectedResume = resumes.find(
    (resume) =>
      (resume.id || resume._id) === selectedResumeId
  );

  useEffect(() => {
    fetchResumes();
  }, []);

  // Load the candidate's uploaded resumes
  async function fetchResumes() {
    setLoading(true);
    setError("");

    try {
      const response = await api.get("/resumes/my_resumes");

      setResumes(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load your resumes."
      );
    } finally {
      setLoading(false);
    }
  }

  // Select a resume and clear previous results
  function selectResume(resume) {
    const resumeId = resume.id || resume._id;

    setSelectedResumeId(resumeId);
    setParsedResume(null);
    setEvaluation(null);
    setAnalysis(null);
    setError("");
    setMessage("");
  }

  // Validate the selected file
  function handleFileChange(event) {
    const selectedFile = event.target.files?.[0];

    setError("");
    setMessage("");

    if (!selectedFile) {
      setFile(null);
      return;
    }

    const extension = selectedFile.name
      .substring(selectedFile.name.lastIndexOf("."))
      .toLowerCase();

    if (![".pdf", ".docx"].includes(extension)) {
      setError("Only PDF and DOCX files are allowed.");
      setFile(null);
      event.target.value = "";
      return;
    }

    if (selectedFile.size > 5 * 1024 * 1024) {
      setError("File size must not exceed 5 MB.");
      setFile(null);
      event.target.value = "";
      return;
    }

    setFile(selectedFile);
  }

  // Upload resume
  async function handleUpload(event) {
    event.preventDefault();

    if (!file) {
      setError("Please select a resume first.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    setUploading(true);
    setError("");
    setMessage("");

    try {
      await api.post("/resumes/upload", formData);

      setMessage("Resume uploaded successfully!");
      setFile(null);
      event.target.reset();

      await fetchResumes();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Resume upload failed."
      );
    } finally {
      setUploading(false);
    }
  }

  // Parse selected resume
  async function handleParse() {
    if (!selectedResumeId) {
      setError("Please select a resume first.");
      return;
    }

    setBusyAction("parse");
    setError("");
    setMessage("");
    setParsedResume(null);
    setEvaluation(null);
    setAnalysis(null);

    try {
      const response = await api.post(
        `/resume-parser/${selectedResumeId}/parse`
      );

      setParsedResume(response.data.parsed_resume);
      setMessage("Resume parsed successfully.");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to parse the selected resume."
      );
    } finally {
      setBusyAction("");
    }
  }

  // Evaluate resume completeness and quality indicators
  async function handleEvaluate() {
    if (!selectedResumeId) {
      setError("Please select a resume first.");
      return;
    }

    setBusyAction("evaluate");
    setError("");
    setMessage("");
    setEvaluation(null);

    try {
      const response = await api.post(
        `/resume-evaluation/${selectedResumeId}/evaluate`
      );

      setEvaluation(response.data);
      setMessage("Resume evaluation completed.");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to evaluate the resume. Parse it first."
      );
    } finally {
      setBusyAction("");
    }
  }

  // Compare resume against a particular job description
  async function handleAnalyze(event) {
    event.preventDefault();

    if (!selectedResumeId) {
      setError("Please select a resume first.");
      return;
    }

    const skills = requiredSkills
      .split(",")
      .map((skill) => skill.trim())
      .filter(Boolean);

    if (skills.length === 0) {
      setError("Enter at least one required skill.");
      return;
    }

    setBusyAction("analyze");
    setError("");
    setMessage("");
    setAnalysis(null);

    try {
      const response = await api.post(
        `/resume-analysis/${selectedResumeId}/analyze`,
        {
          job_title: jobTitle,
          job_description: jobDescription,
          required_skills: skills,
        }
      );

      setAnalysis(response.data);
      setMessage("Job-specific resume analysis completed.");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to analyze the resume. Parse it first."
      );
    } finally {
      setBusyAction("");
    }
  }

  function formatDate(date) {
    if (!date) return "Not available";

    return new Date(date).toLocaleDateString();
  }

  function formatSize(bytes) {
    return `${(bytes / 1024).toFixed(1)} KB`;
  }

  function getScoreClass(score) {
    if (score >= 75) return "score-good";
    if (score >= 50) return "score-medium";
    return "score-low";
  }

  return (
    <div className="resume-page">
      {/* Page heading */}
      <section className="resume-heading">
        <p className="eyebrow">RESUME MANAGEMENT</p>

        <h1>Resume & ATS Analysis</h1>

        <p>
          Upload your resume, extract your skills, and evaluate
          your profile against job requirements.
        </p>
      </section>

      {/* Upload section */}
      <section className="resume-upload-card">
        <h2>Upload your resume</h2>

        <p>
          Supported formats: PDF and DOCX. Maximum size: 5 MB.
        </p>

        <form onSubmit={handleUpload}>
          <input
            type="file"
            accept=".pdf,.docx"
            onChange={handleFileChange}
          />

          {file && (
            <p className="selected-file">
              Selected: {file.name}
            </p>
          )}

          <button
            className="primary-button"
            type="submit"
            disabled={!file || uploading}
          >
            {uploading ? "Uploading..." : "Upload Resume"}
          </button>
        </form>
      </section>

      {/* Messages */}
      {error && (
        <div className="resume-alert resume-alert-error">
          {error}
        </div>
      )}

      {message && (
        <div className="resume-alert resume-alert-success">
          {message}
        </div>
      )}

      {/* Uploaded resume list */}
      <section className="resume-list-section">
        <div className="section-heading">
          <div>
            <h2>Your uploaded resumes</h2>
            <p>Select a resume to parse and analyze it.</p>
          </div>

          <button
            className="refresh-button"
            onClick={fetchResumes}
            disabled={loading}
          >
            {loading ? "Loading..." : "↻ Refresh"}
          </button>
        </div>

        {loading ? (
          <p>Loading your resumes...</p>
        ) : resumes.length === 0 ? (
          <div className="empty-resumes">
            <span>📄</span>
            <h3>No resumes uploaded yet</h3>
            <p>Upload your first resume to get started.</p>
          </div>
        ) : (
          <div className="resume-list">
            {resumes.map((resume) => {
              const resumeId = resume.id || resume._id;

              return (
                <article
                  className={`resume-item ${
                    selectedResumeId === resumeId
                      ? "resume-item-selected"
                      : ""
                  }`}
                  key={resumeId}
                >
                  <div className="resume-file-icon">
                    📄
                  </div>

                  <div className="resume-file-details">
                    <h3>{resume.original_filename}</h3>

                    <p>
                      {resume.file_type.toUpperCase()} ·{" "}
                      {formatSize(resume.file_size)}
                    </p>

                    <span>
                      Uploaded: {formatDate(resume.uploaded_at)}
                    </span>
                  </div>

                  <button
                    className="select-resume-button"
                    onClick={() => selectResume(resume)}
                  >
                    {selectedResumeId === resumeId
                      ? "Selected"
                      : "Select"}
                  </button>
                </article>
              );
            })}
          </div>
        )}
      </section>

      {/* Selected resume actions */}
      {selectedResume && (
        <section className="resume-analysis-workspace">
          <div className="selected-resume-heading">
            <div>
              <p className="eyebrow">SELECTED RESUME</p>
              <h2>{selectedResume.original_filename}</h2>
            </div>

            <span className="selected-label">Active</span>
          </div>

          <div className="resume-action-grid">
            <button
              className="resume-action-button"
              onClick={handleParse}
              disabled={Boolean(busyAction)}
            >
              <span>🔍</span>
              {busyAction === "parse"
                ? "Parsing..."
                : "Parse Resume"}
            </button>

            <button
              className="resume-action-button"
              onClick={handleEvaluate}
              disabled={Boolean(busyAction)}
            >
              <span>📊</span>
              {busyAction === "evaluate"
                ? "Evaluating..."
                : "Evaluate Resume"}
            </button>
          </div>

          {/* Parsed resume results */}
          {parsedResume && (
            <section className="result-card">
              <p className="eyebrow">RESUME PARSING RESULTS</p>

              <h2>Extracted information</h2>

              <div className="contact-grid">
                <div>
                  <span>Email</span>
                  <strong>
                    {parsedResume.information?.email || "Not detected"}
                  </strong>
                </div>

                <div>
                  <span>Phone</span>
                  <strong>
                    {parsedResume.information?.phone || "Not detected"}
                  </strong>
                </div>
              </div>

              <h3>Detected skills</h3>

              {parsedResume.information?.skills?.length > 0 ? (
                <div className="skill-tags">
                  {parsedResume.information.skills.map(
                    (skill, index) => (
                      <span key={`${skill}-${index}`}>
                        {skill}
                      </span>
                    )
                  )}
                </div>
              ) : (
                <p>No skills were detected.</p>
              )}

              <h3>Extracted resume text</h3>

              <pre className="resume-text-preview">
                {parsedResume.extracted_text ||
                  "No extracted text available."}
              </pre>
            </section>
          )}

          {/* Resume evaluation results */}
          {evaluation && (
            <section className="result-card">
              <p className="eyebrow">RESUME EVALUATION</p>

              <h2>Resume completeness</h2>

              <div className="score-summary">
                <div
                  className={`score-circle ${getScoreClass(
                    evaluation.overall_score
                  )}`}
                >
                  {evaluation.overall_score}%
                </div>

                <div>
                  <h3>Overall completeness score</h3>
                  <p>
                    Based on the sections and contact information
                    detected in your resume.
                  </p>
                </div>
              </div>

              <div className="score-grid">
                <div>
                  <span>Section score</span>
                  <strong>{evaluation.section_score}%</strong>
                </div>

                <div>
                  <span>Contact score</span>
                  <strong>{evaluation.contact_score}%</strong>
                </div>

                <div>
                  <span>Word count</span>
                  <strong>{evaluation.word_count}</strong>
                </div>
              </div>

              <h3>Section checks</h3>

              <div className="check-list">
                {Object.entries(
                  evaluation.detected_sections || {}
                ).map(([section, detected]) => (
                  <div key={section}>
                    <span>
                      {section.replaceAll("_", " ")}
                    </span>

                    <strong className={detected ? "check-yes" : "check-no"}>
                      {detected ? "Detected" : "Missing"}
                    </strong>
                  </div>
                ))}
              </div>

              <h3>Contact information checks</h3>

              <div className="check-list">
                {Object.entries(
                  evaluation.contact_information || {}
                ).map(([field, value]) => (
                  <div key={field}>
                    <span>{field}</span>
                    <strong>{value || "Not detected"}</strong>
                  </div>
                ))}
              </div>

              <div className="strength-improvement-grid">
                <div>
                  <h3>Strengths</h3>

                  {evaluation.strengths?.length > 0 ? (
                    <ul>
                      {evaluation.strengths.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>
                  ) : (
                    <p>No strengths identified.</p>
                  )}
                </div>

                <div>
                  <h3>Areas to improve</h3>

                  {evaluation.improvements?.length > 0 ? (
                    <ul>
                      {evaluation.improvements.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>
                  ) : (
                    <p>No improvements suggested.</p>
                  )}
                </div>
              </div>

              <h3>Detected skills</h3>

              <div className="skill-tags">
                {(evaluation.detected_skills || []).map(
                  (skill, index) => (
                    <span key={`${skill}-${index}`}>
                      {skill}
                    </span>
                  )
                )}
              </div>
            </section>
          )}

          {/* Job-specific ATS analysis form */}
          <section className="result-card ats-form-card">
            <p className="eyebrow">JOB-SPECIFIC ANALYSIS</p>

            <h2>Analyze against a job description</h2>

            <p>
              Enter the target job details to compare your resume
              with the required skills and keywords.
            </p>

            <form onSubmit={handleAnalyze}>
              <label htmlFor="job-title">Job title</label>

              <input
                id="job-title"
                type="text"
                value={jobTitle}
                onChange={(event) => setJobTitle(event.target.value)}
                placeholder="Example: Java Backend Developer"
                minLength={2}
                maxLength={150}
                required
              />

              <label htmlFor="job-description">
                Job description
              </label>

              <textarea
                id="job-description"
                value={jobDescription}
                onChange={(event) =>
                  setJobDescription(event.target.value)
                }
                placeholder="Paste the job description here..."
                minLength={30}
                maxLength={10000}
                rows={6}
                required
              />

              <label htmlFor="required-skills">
                Required skills
              </label>

              <input
                id="required-skills"
                type="text"
                value={requiredSkills}
                onChange={(event) =>
                  setRequiredSkills(event.target.value)
                }
                placeholder="Java, Spring Boot, SQL, REST API"
                required
              />

              <p className="form-hint">
                Separate each skill with a comma.
              </p>

              <button
                className="primary-button"
                type="submit"
                disabled={Boolean(busyAction)}
              >
                {busyAction === "analyze"
                  ? "Analyzing..."
                  : "Analyze Resume"}
              </button>
            </form>
          </section>

          {/* ATS analysis results */}
          {analysis && (
            <section className="result-card">
              <p className="eyebrow">ATS ANALYSIS RESULTS</p>

              <h2>{analysis.job_title}</h2>

              <div className="score-summary">
                <div
                  className={`score-circle ${getScoreClass(
                    analysis.overall_match_score
                  )}`}
                >
                  {analysis.overall_match_score}%
                </div>

                <div>
                  <h3>Overall job match score</h3>
                  <p>
                    This score combines skill match and keyword match
                    using your backend's configured weighting.
                  </p>
                </div>
              </div>

              <div className="score-grid">
                <div>
                  <span>Skill match</span>
                  <strong>
                    {analysis.skill_match_percentage}%
                  </strong>
                </div>

                <div>
                  <span>Keyword match</span>
                  <strong>
                    {analysis.keyword_match_percentage}%
                  </strong>
                </div>

                <div>
                  <span>Overall match</span>
                  <strong>
                    {analysis.overall_match_score}%
                  </strong>
                </div>
              </div>

              <h3>Matched skills</h3>

              {analysis.matched_skills?.length > 0 ? (
                <div className="skill-tags">
                  {analysis.matched_skills.map((skill, index) => (
                    <span className="matched-skill" key={index}>
                      ✓ {skill}
                    </span>
                  ))}
                </div>
              ) : (
                <p>No required skills matched.</p>
              )}

              <h3>Missing skills</h3>

              {analysis.missing_skills?.length > 0 ? (
                <div className="skill-tags">
                  {analysis.missing_skills.map((skill, index) => (
                    <span className="missing-skill" key={index}>
                      {skill}
                    </span>
                  ))}
                </div>
              ) : (
                <p>All specified required skills were matched.</p>
              )}

              <h3>Recommendations</h3>

              <ul className="recommendation-list">
                {analysis.recommendations?.map((item, index) => (
                  <li key={index}>{item}</li>
                ))}
              </ul>
            </section>
          )}
        </section>
      )}
    </div>
  );
}

export default Resume;
