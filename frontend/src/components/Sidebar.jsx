import { NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const candidateLinks = [
  { to: "/", label: "Dashboard", icon: "▦", end: true },
  { to: "/profile", label: "My Profile", icon: "👤" },
  { to: "/interview", label: "Mock Interview", icon: "◎" },
  { to: "/resumes", label: "Resume Analysis", icon: "▤" },
  { to: "/coding-practice", label: "Coding Practice", icon: "⌘" },
  { to: "/company-roadmaps", label: "Company Roadmaps", icon: "◇" },
  { to: "/skill-analysis", label: "Skill Analysis", icon: "↗" },
  { to: "/jobs", label: "Job Recommendations", icon: "✧" },
  { to: "/performance-report", label: "Performance Report", icon: "📈", },
  { to: "/notifications", label: "Notifications", icon: "🔔" },
  { to: "/preparation-plan", label: "Preparation Plan", icon: "📅" },
];

const recruiterLinks = [
  { to: "/recruiter", label: "Recruiter Dashboard", icon: "▦", end: true },
  { to: "/notifications", label: "Notifications", icon: "🔔" },
];

const adminLinks = [
  { to: "/admin", label: "Admin Console", icon: "▦", end: true },
  { to: "/company-roadmaps", label: "Company Roadmaps", icon: "◇" },
  { to: "/notifications", label: "Notifications", icon: "🔔" },
];

function Sidebar() {
  const { user } = useAuth();

  const getInitial = () => {
    const displayName = user?.name || user?.full_name || "U";
    return displayName.charAt(0).toUpperCase();
  };

  const links =
    user?.role === "admin"
      ? adminLinks
      : user?.role === "recruiter"
      ? recruiterLinks
      : candidateLinks;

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
        {links.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.end}
            className={({ isActive }) =>
              `nav-item ${isActive ? "active" : ""}`
            }
          >
            <span>{item.icon}</span>
            {item.label}
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-bottom">
        <div className="profile-avatar">{getInitial()}</div>

        <div>
          <strong>{user?.name || user?.full_name || "User"}</strong>
          <span>{user?.role || "candidate"}</span>
        </div>
      </div>
    </aside>
  );
}

export default Sidebar;
