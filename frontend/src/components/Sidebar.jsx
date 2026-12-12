import { NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

function Sidebar() {
  const { user } = useAuth();

  const getInitial = () => {
    return user?.name?.charAt(0).toUpperCase() || "U";
  };

  return (
    <aside className="sidebar">
      <div className="brand">
        <span className="brand-icon">AI</span>

        <div>
          <h2>CareerPilot</h2>
          <span>Interview Intelligence</span>
        </div>
      </div>

      <p className="nav-heading">WORKSPACE</p>

      <nav className="navigation">
        <NavLink
          to="/"
          end
          className={({ isActive }) =>
            `nav-item ${isActive ? "active" : ""}`
          }
        >
          <span>▦</span>
          Dashboard
        </NavLink>

        <NavLink
          to="/interview"
          className={({ isActive }) =>
            `nav-item ${isActive ? "active" : ""}`
          }
        >
          <span>◎</span>
          Mock Interview
        </NavLink>

        <div className="nav-item disabled-nav">
          <span>▤</span>
          Resume Analysis
        </div>

        <div className="nav-item disabled-nav">
          <span>⌘</span>
          Coding Practice
        </div>

        <div className="nav-item disabled-nav">
          <span>◇</span>
          Company Roadmaps
        </div>

        <div className="nav-item disabled-nav">
          <span>↗</span>
          Skill Analysis
        </div>

        <div className="nav-item disabled-nav">
          <span>✧</span>
          Job Recommendations
        </div>
      </nav>

      <div className="sidebar-bottom">
        <div className="profile-avatar">{getInitial()}</div>

        <div>
          <strong>{user?.name || "Candidate"}</strong>
          <span>{user?.role || "Interview preparation"}</span>
        </div>
      </div>
    </aside>
  );
}

export default Sidebar;