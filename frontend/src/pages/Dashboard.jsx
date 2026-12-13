import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import api from "../api/axios";

const modules = [
  {
    icon: "🎯",
    title: "AI Mock Interview",
    description:
      "Practice role-specific interview questions and receive AI-powered feedback.",
    action: "Start Interview",
    color: "purple",
    path: "/interview",
  },
  {
    icon: "📄",
    title: "Resume & ATS Analysis",
    description:
      "Analyze your resume and identify skills relevant to your target job.",
    action: "Analyze Resume",
    color: "blue",
    path: "/resumes",
  },
  {
    icon: "💻",
    title: "Coding Practice",
    description:
      "Practice programming problems and evaluate your solutions.",
    action: "Practice Coding",
    color: "green",
    path: "/coding-practice",
  },
  {
    icon: "🧭",
    title: "Company Roadmaps",
    description:
      "Prepare for company-specific hiring processes and interview rounds.",
    action: "Explore Roadmaps",
    color: "orange",
  },
  {
    icon: "📊",
    title: "Skill Gap Analysis",
    description:
      "Identify the skills you need to improve for your target role.",
    action: "Analyze Skills",
    color: "pink",
  },
  {
    icon: "🚀",
    title: "Job Recommendations",
    description:
      "Explore relevant career opportunities and improve your profile.",
    action: "Explore Jobs",
    color: "cyan",
  },
];

const initialStats = {
  total_interviews: 0,
  completed_interviews: 0,
  total_coding_submissions: 0,
  average_coding_score: 0,
  total_skills: 0,
  overall_skill_score: null,
  total_applications: 0,
  application_status_counts: {},
  total_resumes: 0,
};

function Dashboard() {
  const [activeModule, setActiveModule] = useState("");
  const [stats, setStats] = useState(initialStats);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const navigate = useNavigate();

  useEffect(() => {
    fetchDashboard();
  }, []);

  async function fetchDashboard() {
    setLoading(true);
    setError("");

    try {
      const response = await api.get("/dashboard/candidate");
      setStats({
        ...initialStats,
        ...response.data,
      });
    } catch (err) {
      if (!err.response) {
        setError(
          "Cannot connect to the backend. Please start FastAPI."
        );
      } else {
        setError(
          err.response.data?.detail ||
          "Unable to load dashboard statistics."
        );
      }
    } finally {
      setLoading(false);
    }
  }

  function openModule(module) {
    if (module.path) {
      navigate(module.path);
    } else {
      setActiveModule(module.title);
    }
  }

  const statistics = [
    {
      label: "Total Interviews",
      value: stats.total_interviews,
      icon: "🎯",
      color: "purple",
    },
    {
      label: "Completed Interviews",
      value: stats.completed_interviews,
      icon: "✅",
      color: "green",
    },
    {
      label: "Coding Submissions",
      value: stats.total_coding_submissions,
      icon: "💻",
      color: "blue",
    },
    {
      label: "Average Coding Score",
      value: `${stats.average_coding_score}%`,
      icon: "📈",
      color: "orange",
    },
    {
      label: "Skills Identified",
      value: stats.total_skills,
      icon: "🧠",
      color: "pink",
    },
    {
      label: "Job Applications",
      value: stats.total_applications,
      icon: "📨",
      color: "cyan",
    },
    {
      label: "Uploaded Resumes",
      value: stats.total_resumes,
      icon: "📄",
      color: "blue",
    },
    {
      label: "Overall Skill Score",
      value:
        stats.overall_skill_score == null
          ? "Not available"
          : `${stats.overall_skill_score}%`,
      icon: "⭐",
      color: "purple",
    },
  ];

  return (
    <>
      <section className="welcome">
        <div>
          <p className="eyebrow">
            YOUR CAREER, YOUR NEXT STEP
          </p>

          <h1>Prepare smarter. Interview better.</h1>

          <p className="welcome-text">
            Build confidence, strengthen your skills, and prepare
            for your next opportunity.
          </p>
        </div>

        <div className="welcome-art" aria-hidden="true">
          <div className="art-circle">AI</div>
          <span className="art-star star-one">✦</span>
          <span className="art-star star-two">✧</span>
          <span className="art-orbit" />
        </div>
      </section>

      {/* Live candidate statistics */}
      <section className="section">
        <div className="section-heading">
          <div>
            <h2>Your progress overview</h2>
            <p>
              Statistics retrieved from your CareerPilot account.
            </p>
          </div>

          <button
            className="refresh-button"
            onClick={fetchDashboard}
            disabled={loading}
          >
            {loading ? "Loading..." : "↻ Refresh"}
          </button>
        </div>

        {error && (
          <div className="dashboard-error">
            {error}
            <button onClick={fetchDashboard}>Retry</button>
          </div>
        )}

        <div className="stats-grid">
          {statistics.map((item) => (
            <article className="stat-card" key={item.label}>
              <div className={`module-icon ${item.color}`}>
                {item.icon}
              </div>

              <div>
                <p>{item.label}</p>

                <h3>
                  {loading ? "..." : item.value}
                </h3>
              </div>
            </article>
          ))}
        </div>

        <div className="application-summary">
          <h3>Application status overview</h3>

          <div className="application-status-grid">
            {Object.entries(stats.application_status_counts || {}).map(
              ([status, count]) => (
                <div className="application-status" key={status}>
                  <span>
                    {status.replaceAll("_", " ")}
                  </span>
                  <strong>{loading ? "..." : count}</strong>
                </div>
              )
            )}
          </div>
        </div>
      </section>

      {/* Existing preparation modules */}
      <section className="section">
        <div className="section-heading">
          <div>
            <h2>Your preparation workspace</h2>
            <p>Choose a module to continue your preparation.</p>
          </div>

          <span className="module-count">6 modules</span>
        </div>

        <div className="module-grid">
          {modules.map((module) => (
            <article className="module-card" key={module.title}>
              <div className={`module-icon ${module.color}`}>
                {module.icon}
              </div>

              <h3>{module.title}</h3>

              <p>{module.description}</p>

              <button
                className="module-action"
                onClick={() => openModule(module)}
              >
                {module.action}
                <span>→</span>
              </button>
            </article>
          ))}
        </div>
      </section>

      <section className="bottom-panel">
        <div>
          <p className="eyebrow">YOUR NEXT MILESTONE</p>

          <h2>
            Every interview is an opportunity to improve.
          </h2>

          <p>
            Start with a mock interview and use your feedback
            to guide your preparation.
          </p>
        </div>

        <button
          className="primary-button"
          onClick={() => navigate("/interview")}
        >
          Begin preparation <span>→</span>
        </button>
      </section>

      <footer>
        AI-Powered Interview Preparation and Candidate Evaluation
        Platform
        <span>Stage-I Development</span>
      </footer>

      {activeModule && (
        <div
          className="modal-overlay"
          onClick={() => setActiveModule("")}
        >
          <section
            className="module-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="module-modal-title"
            onClick={(event) => event.stopPropagation()}
          >
            <button
              className="close-button"
              aria-label="Close"
              onClick={() => setActiveModule("")}
            >
              ×
            </button>

            <div className="module-icon purple">✦</div>

            <p className="eyebrow">PROJECT MODULE</p>

            <h2 id="module-modal-title">{activeModule}</h2>

            <p>
              This module is planned for implementation. Its
              functional workflow will be connected as development
              progresses.
            </p>

            <button
              className="primary-button"
              onClick={() => setActiveModule("")}
            >
              Back to dashboard
            </button>
          </section>
        </div>
      )}
    </>
  );
}

export default Dashboard;