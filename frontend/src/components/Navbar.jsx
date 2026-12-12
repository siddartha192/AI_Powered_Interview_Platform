import { useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

function Navbar() {
  const location = useLocation();
  const navigate = useNavigate();

  const { user, logout } = useAuth();

  const getPageName = () => {
    if (location.pathname === "/") return "Dashboard";

    if (location.pathname === "/interview") {
      return "Mock Interview";
    }

    return "Workspace";
  };

  const getInitial = () => {
    return user?.name?.charAt(0).toUpperCase() || "U";
  };

  const handleLogout = () => {
    logout();
    navigate("/login", { replace: true });
  };

  return (
    <header className="topbar">
      <div className="breadcrumb">
        Workspace / {getPageName()}
      </div>

      <div className="topbar-right">
        <span className="status-dot" />

        <span>Development Preview</span>

        <div className="small-avatar">{getInitial()}</div>

        <button
          className="logout-button"
          onClick={handleLogout}
        >
          Logout
        </button>
      </div>
    </header>
  );
}

export default Navbar;