import { useEffect, useState } from "react";
import api from "../api/axios";

function Resume() {
  const [file, setFile] = useState(null);
  const [resumes, setResumes] = useState([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    fetchResumes();
  }, []);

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

  function handleFileChange(event) {
    const selectedFile = event.target.files?.[0];

    setError("");
    setMessage("");

    if (!selectedFile) {
      setFile(null);
      return;
    }

    const allowedExtensions = [".pdf", ".docx"];
    const extension = selectedFile.name
      .substring(selectedFile.name.lastIndexOf("."))
      .toLowerCase();

    if (!allowedExtensions.includes(extension)) {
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
        "Resume upload failed. Please try again."
      );
    } finally {
      setUploading(false);
    }
  }

  function formatDate(date) {
    if (!date) return "Not available";

    return new Date(date).toLocaleDateString();
  }

  function formatSize(bytes) {
    return `${(bytes / 1024).toFixed(1)} KB`;
  }

  return (
    <div className="resume-page">
      <section className="resume-heading">
        <p className="eyebrow">RESUME MANAGEMENT</p>
        <h1>Resume & ATS Analysis</h1>
        <p>
          Upload your resume to extract your skills and evaluate
          your profile against job requirements.
        </p>
      </section>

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

        {error && (
          <p className="resume-error">{error}</p>
        )}

        {message && (
          <p className="resume-success">{message}</p>
        )}
      </section>

      <section className="resume-list-section">
        <div className="section-heading">
          <div>
            <h2>Your uploaded resumes</h2>
            <p>Manage your existing resume files.</p>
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
            {resumes.map((resume) => (
              <article
                className="resume-item"
                key={resume.id || resume._id}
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
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

export default Resume;