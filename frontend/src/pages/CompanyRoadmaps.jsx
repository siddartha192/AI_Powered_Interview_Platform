import { useEffect, useMemo, useState } from "react";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";
import "./CompanyRoadmaps.css";

function CompanyRoadmaps() {
  const { user } = useAuth();
  const isCandidate = user?.role === "candidate";

  const [roadmaps, setRoadmaps] = useState([]);
  const [selectedRoadmap, setSelectedRoadmap] = useState(null);
  const [progressData, setProgressData] = useState(null);
  const [updatingTopicId, setUpdatingTopicId] = useState("");

  const [search, setSearch] = useState("");
  const [difficulty, setDifficulty] = useState("all");

  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [error, setError] = useState("");
  const [statusMessage, setStatusMessage] = useState("");

  // AI Roadmap Generator state
  const [companyName, setCompanyName] = useState("");
  const [roleTitle, setRoleTitle] = useState("");
  const [experienceLevel, setExperienceLevel] = useState("fresher");
  const [skillsInput, setSkillsInput] = useState("");
  const [forceRegenerate, setForceRegenerate] = useState(false);
  const [generating, setGenerating] = useState(false);

  useEffect(() => {
    fetchRoadmaps();
  }, []);

  async function fetchRoadmaps() {
    try {
      setLoading(true);
      setError("");

      const response = await api.get("/company-roadmaps/");
      setRoadmaps(response.data.roadmaps || []);
    } catch (err) {
      console.error("Roadmap loading error:", err);
      setError(
        err.response?.data?.detail || "Unable to load company roadmaps."
      );
    } finally {
      setLoading(false);
    }
  }

  async function openRoadmap(roadmapId) {
    try {
      setDetailLoading(true);
      setError("");
      setStatusMessage("");
      setProgressData(null);

      if (isCandidate) {
        try {
          const progressRes = await api.get(
            `/company-roadmaps/${roadmapId}/progress`
          );
          setSelectedRoadmap(progressRes.data.roadmap);
          setProgressData(progressRes.data);
          return;
        } catch {
          // Fallback to direct roadmap load if progress endpoint fails
        }
      }

      const response = await api.get(`/company-roadmaps/${roadmapId}`);
      setSelectedRoadmap(response.data);
    } catch (err) {
      console.error("Roadmap detail error:", err);
      setError(
        err.response?.data?.detail || "Unable to load roadmap details."
      );
    } finally {
      setDetailLoading(false);
    }
  }

  async function handleGenerateRoadmap(event) {
    event.preventDefault();
    if (!companyName.trim() || !roleTitle.trim()) {
      setError("Please enter both a company name and a target role.");
      return;
    }

    const skills = skillsInput
      .split(",")
      .map((item) => item.trim())
      .filter(Boolean);

    setGenerating(true);
    setError("");
    setStatusMessage("");

    try {
      const response = await api.post(
        "/company-roadmaps/generate",
        {
          company_name: companyName.trim(),
          role_title: roleTitle.trim(),
          experience_level: experienceLevel,
          skills,
          force_regenerate: forceRegenerate,
        },
        { timeout: 120000 }
      );

      const createdRoadmap = response.data.roadmap;
      setStatusMessage(
        response.data.message || "Preparation roadmap ready!"
      );
      await fetchRoadmaps();

      if (createdRoadmap?.id) {
        await openRoadmap(createdRoadmap.id);
      }
    } catch (err) {
      console.error("Roadmap generation error:", err);
      setError(
        err.response?.data?.detail ||
          "Unable to generate roadmap right now. Check backend AI/research keys."
      );
    } finally {
      setGenerating(false);
    }
  }

  async function handleTopicStatusChange(topicId, nextStatus) {
    if (!selectedRoadmap?.id || !isCandidate) return;

    setUpdatingTopicId(topicId);
    setError("");

    try {
      await api.put(`/company-roadmaps/${selectedRoadmap.id}/progress`, {
        topic_id: topicId,
        status: nextStatus,
      });

      const progressRes = await api.get(
        `/company-roadmaps/${selectedRoadmap.id}/progress`
      );
      setSelectedRoadmap(progressRes.data.roadmap);
      setProgressData(progressRes.data);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to update topic progress."
      );
    } finally {
      setUpdatingTopicId("");
    }
  }

  const filteredRoadmaps = useMemo(() => {
    return roadmaps.filter((roadmap) => {
      const searchText = search.toLowerCase();

      const matchesSearch =
        (roadmap.company_name || "").toLowerCase().includes(searchText) ||
        (roadmap.role_title || "").toLowerCase().includes(searchText) ||
        (roadmap.skills || []).some((skill) =>
          skill.toLowerCase().includes(searchText)
        );

      const matchesDifficulty =
        difficulty === "all" || roadmap.difficulty === difficulty;

      return matchesSearch && matchesDifficulty;
    });
  }, [roadmaps, search, difficulty]);

  function countTopics(phases = []) {
    return phases.reduce(
      (total, phase) => total + (phase.topics?.length || 0),
      0
    );
  }

  function closeRoadmap() {
    setSelectedRoadmap(null);
    setProgressData(null);
    setStatusMessage("");
  }

  const activePhases =
    progressData?.phases || selectedRoadmap?.phases || [];

  return (
    <main className="roadmaps-page">
      {/* Page heading */}
      <section className="roadmaps-header">
        <div>
          <p className="roadmaps-eyebrow">CAREER PREPARATION</p>
          <h1>Company Preparation Roadmaps</h1>
          <p>
            Research company hiring patterns with AI and web intelligence, or
            follow structured learning paths and track your topic mastery.
          </p>
        </div>

        <div className="roadmaps-header-icon">🧭</div>
      </section>

      {/* AI Roadmap Generator (Candidate) */}
      {!selectedRoadmap && isCandidate && (
        <section className="roadmap-generator-card">
          <div className="generator-heading">
            <div>
              <p className="roadmaps-eyebrow">AI + WEB RESEARCH GENERATOR</p>
              <h2>Generate a Company-Specific Roadmap</h2>
              <p>
                Uses Tavily public web research + Google Gemini to build a
                tailored multi-phase preparation plan with verified sources.
              </p>
            </div>
          </div>

          <form className="generator-form" onSubmit={handleGenerateRoadmap}>
            <div className="generator-grid">
              <label>
                Company Name
                <input
                  type="text"
                  value={companyName}
                  onChange={(e) => setCompanyName(e.target.value)}
                  placeholder="e.g. Infosys, Google, Amazon"
                  minLength={2}
                  maxLength={100}
                  required
                />
              </label>

              <label>
                Target Job Role
                <input
                  type="text"
                  value={roleTitle}
                  onChange={(e) => setRoleTitle(e.target.value)}
                  placeholder="e.g. Java Developer, Backend Engineer"
                  minLength={2}
                  maxLength={100}
                  required
                />
              </label>

              <label>
                Experience Level
                <select
                  value={experienceLevel}
                  onChange={(e) => setExperienceLevel(e.target.value)}
                >
                  <option value="fresher">Fresher</option>
                  <option value="entry_level">Entry Level</option>
                  <option value="intermediate">Intermediate</option>
                  <option value="experienced">Experienced</option>
                </select>
              </label>

              <label>
                Current / Focus Skills
                <input
                  type="text"
                  value={skillsInput}
                  onChange={(e) => setSkillsInput(e.target.value)}
                  placeholder="Java, Spring Boot, SQL, DSA"
                />
              </label>
            </div>

            <div className="generator-actions">
              <label className="generator-checkbox">
                <input
                  type="checkbox"
                  checked={forceRegenerate}
                  onChange={(e) => setForceRegenerate(e.target.checked)}
                />
                <span>Force fresh AI research &amp; generation</span>
              </label>

              <button
                type="submit"
                className="roadmap-generate-btn"
                disabled={generating}
              >
                {generating
                  ? "Researching & Generating..."
                  : "✦ Generate AI Roadmap"}
              </button>
            </div>
          </form>
        </section>
      )}

      {/* Search and filters */}
      {!selectedRoadmap && (
        <section className="roadmap-filters">
          <input
            type="text"
            placeholder="Search company, role or skill..."
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />

          <select
            value={difficulty}
            onChange={(event) => setDifficulty(event.target.value)}
          >
            <option value="all">All Difficulties</option>
            <option value="beginner">Beginner</option>
            <option value="intermediate">Intermediate</option>
            <option value="advanced">Advanced</option>
          </select>

          <button onClick={fetchRoadmaps} disabled={loading}>
            {loading ? "Loading..." : "↻ Refresh"}
          </button>
        </section>
      )}

      {/* Alerts */}
      {statusMessage && (
        <div className="roadmap-success">{statusMessage}</div>
      )}

      {error && (
        <div className="roadmap-error">
          {error}
          <button onClick={fetchRoadmaps}>Retry</button>
        </div>
      )}

      {/* Roadmap list */}
      {!selectedRoadmap && (
        <section className="roadmap-list-section">
          <div className="roadmap-section-heading">
            <div>
              <h2>Available Roadmaps</h2>
              <p>
                Explore preparation plans for different companies and job roles.
              </p>
            </div>

            <span>{filteredRoadmaps.length} Roadmaps</span>
          </div>

          {loading && (
            <p className="roadmap-message">Loading company roadmaps...</p>
          )}

          {!loading && filteredRoadmaps.length === 0 && (
            <div className="roadmap-empty">
              <span>🧭</span>
              <h3>No roadmaps found</h3>
              <p>
                Try changing your filter or generate a new AI roadmap above.
              </p>
            </div>
          )}

          <div className="roadmap-grid">
            {filteredRoadmaps.map((roadmap) => (
              <article className="roadmap-card" key={roadmap.id}>
                <div className="roadmap-card-top">
                  <div className="company-icon">
                    {roadmap.company_name?.charAt(0).toUpperCase()}
                  </div>

                  <span className={`difficulty-tag ${roadmap.difficulty}`}>
                    {roadmap.difficulty}
                  </span>
                </div>

                <h3>{roadmap.company_name}</h3>
                <h4>{roadmap.role_title}</h4>

                <p className="roadmap-description">
                  {roadmap.description ||
                    "Follow this structured preparation roadmap."}
                </p>

                <div className="roadmap-meta">
                  <span>⏱ {roadmap.duration_weeks} Weeks</span>
                  <span>📚 {countTopics(roadmap.phases)} Topics</span>
                  <span>🗂 {roadmap.phases?.length || 0} Phases</span>
                </div>

                <div className="roadmap-skills">
                  {(roadmap.skills || []).slice(0, 5).map((skill) => (
                    <span key={skill}>{skill}</span>
                  ))}
                </div>

                <button
                  className="roadmap-open-button"
                  onClick={() => openRoadmap(roadmap.id)}
                >
                  Explore &amp; Track Roadmap <span>→</span>
                </button>
              </article>
            ))}
          </div>
        </section>
      )}

      {/* Individual roadmap details */}
      {selectedRoadmap && (
        <section className="roadmap-details">
          <button className="roadmap-back-button" onClick={closeRoadmap}>
            ← Back to Roadmaps
          </button>

          {detailLoading ? (
            <p className="roadmap-message">Loading roadmap details...</p>
          ) : (
            <>
              <div className="roadmap-detail-header">
                <span className={`difficulty-tag ${selectedRoadmap.difficulty}`}>
                  {selectedRoadmap.difficulty}
                </span>

                <h2>{selectedRoadmap.company_name}</h2>
                <h3>{selectedRoadmap.role_title}</h3>
                <p>{selectedRoadmap.description}</p>

                <div className="roadmap-meta">
                  <span>⏱ {selectedRoadmap.duration_weeks} Weeks</span>
                  <span>📚 {countTopics(activePhases)} Topics</span>
                  <span>🗂 {activePhases.length} Phases</span>
                </div>

                {progressData && (
                  <div className="roadmap-progress-box">
                    <div className="progress-box-top">
                      <span>Your Preparation Progress</span>
                      <strong>
                        {progressData.completed_topics} /{" "}
                        {progressData.total_topics} topics completed (
                        {progressData.completion_percentage}%)
                      </strong>
                    </div>
                    <div className="roadmap-progress-track">
                      <div
                        className="roadmap-progress-fill"
                        style={{
                          width: `${progressData.completion_percentage || 0}%`,
                        }}
                      />
                    </div>
                  </div>
                )}

                {selectedRoadmap.source_disclaimer && (
                  <p className="roadmap-disclaimer">
                    {selectedRoadmap.source_disclaimer}
                  </p>
                )}
              </div>

              <div className="roadmap-detail-skills">
                <h3>Required Skills</h3>
                <div className="roadmap-skills">
                  {(selectedRoadmap.skills || []).map((skill) => (
                    <span key={skill}>{skill}</span>
                  ))}
                </div>
              </div>

              <h3 className="roadmap-phase-heading">Learning Roadmap</h3>

              <div className="roadmap-phases">
                {activePhases.map((phase, index) => (
                  <article
                    className="roadmap-phase"
                    key={phase.phase_id || index}
                  >
                    <div className="phase-heading">
                      <span>Phase {index + 1}</span>
                      <h3>{phase.phase_title}</h3>
                    </div>

                    {phase.description && <p>{phase.description}</p>}

                    <div className="phase-topics">
                      {(phase.topics || []).map((topic, topicIndex) => {
                        const topicId = topic.topic_id;
                        const currentStatus = topic.status || "not_started";
                        const isBusy = updatingTopicId === topicId;

                        return (
                          <div
                            className={`phase-topic ${
                              currentStatus === "completed"
                                ? "topic-completed"
                                : ""
                            }`}
                            key={topicId || topicIndex}
                          >
                            <div className="phase-topic-body">
                              <div className="topic-title-row">
                                <strong>{topic.title}</strong>
                                <span
                                  className={
                                    topic.is_mandatory
                                      ? "mandatory-label"
                                      : "optional-label"
                                  }
                                >
                                  {topic.is_mandatory
                                    ? "Mandatory"
                                    : "Optional"}
                                </span>
                              </div>

                              <p>
                                {topic.description ||
                                  "Study and practice this topic."}
                              </p>

                              <span className="topic-hours">
                                ⏱ {topic.estimated_hours} hours
                              </span>

                              {topic.resources?.length > 0 && (
                                <div className="topic-resources">
                                  {topic.resources.map((url, rIdx) => (
                                    <a
                                      key={`${url}-${rIdx}`}
                                      href={url}
                                      target="_blank"
                                      rel="noopener noreferrer"
                                    >
                                      ↗ Resource {rIdx + 1}
                                    </a>
                                  ))}
                                </div>
                              )}
                            </div>

                            {isCandidate && topicId && (
                              <div className="topic-status-controls">
                                <select
                                  aria-label={`Progress for ${topic.title}`}
                                  value={currentStatus}
                                  disabled={isBusy}
                                  onChange={(e) =>
                                    handleTopicStatusChange(
                                      topicId,
                                      e.target.value
                                    )
                                  }
                                >
                                  <option value="not_started">
                                    Not Started
                                  </option>
                                  <option value="in_progress">
                                    In Progress
                                  </option>
                                  <option value="completed">Completed</option>
                                </select>
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  </article>
                ))}
              </div>

              {selectedRoadmap.research_sources?.length > 0 && (
                <section className="roadmap-sources-card">
                  <h3>Research Sources</h3>
                  <p>
                    Public sources consulted while generating this roadmap:
                  </p>
                  <div className="sources-list">
                    {selectedRoadmap.research_sources.map((src, idx) => (
                      <a
                        key={`${src.url}-${idx}`}
                        href={src.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="source-item"
                      >
                        <strong>{src.title || src.domain}</strong>
                        <span>{src.domain || src.url}</span>
                        {src.snippet && <p>{src.snippet}</p>}
                      </a>
                    ))}
                  </div>
                </section>
              )}
            </>
          )}
        </section>
      )}
    </main>
  );
}

export default CompanyRoadmaps;
