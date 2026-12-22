import { useEffect, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";

const routeTitles = {
  "/": "Dashboard",
  "/profile": "My Profile",
  "/interview": "Mock Interview",
  "/resumes": "Resume & ATS Analysis",
  "/coding-practice": "Coding Practice",
  "/company-roadmaps": "Company Roadmaps",
  "/skill-analysis": "Skill Gap Analysis",
  "/jobs": "Job Recommendations",
  "/notifications": "Notifications",
  "/recruiter": "Recruiter Workspace",
  "/admin": "Admin Console",
};

function Navbar() {
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    let active = true;

    async function fetchUnreadCount() {
      try {
        const res = await api.get("/notifications/unread-count");
        if (active) {
          setUnreadCount(res.data?.unread_count || 0);
        }
      } catch {
        // Ignore transient count fetch errors in topbar
      }
    }

    fetchUnreadCount();
    return () => {
      active = false;
    };
  }, [location.pathname]);

  const getPageName = () => routeTitles[location.pathname] || "Workspace";

  const getInitial = () => {
    const displayName = user?.name || user?.full_name || "U";
    return displayName.charAt(0).toUpperCase();
  };

  const handleLogout = () => {
    logout();
    navigate("/login", { replace: true });
  };

  return (
    <header className="topbar">
      <div className="breadcrumb">Workspace / {getPageName()}</div>

      <div className="topbar-right">
        <span className="status-dot" />
        <span>CareerPilot Live</span>

        <button
          type="button"
          className="notif-pill-button"
          onClick={() => navigate("/notifications")}
          title="View notifications"
        >
          <span>🔔</span>
          {unreadCount > 0 && (
            <span className="notif-badge">{unreadCount}</span>
          )}
        </button>

        <div className="small-avatar">{getInitial()}</div>

        <button className="logout-button" onClick={handleLogout}>
          Logout
        </button>
      </div>
    </header>
  );
}

export default Navbar;
