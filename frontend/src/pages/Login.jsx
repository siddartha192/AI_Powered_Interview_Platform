import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const BLOCKED_DOMAINS = new Set([
  "example.com",
  "example.org",
  "example.net",
  "test.com",
  "localhost",
  "invalid",
]);

const BLOCKED_TLDS = new Set([
  "example",
  "test",
  "invalid",
  "localhost",
  "local",
]);

function getBlockedEmailReason(rawEmail) {
  const normalized = rawEmail.trim().toLowerCase();
  const atIndex = normalized.lastIndexOf("@");

  if (atIndex <= 0 || atIndex === normalized.length - 1) {
    return "Enter a valid email address.";
  }

  const domain = normalized.slice(atIndex + 1);
  const tld = domain.split(".").pop();

  if (BLOCKED_DOMAINS.has(domain) || BLOCKED_TLDS.has(tld)) {
    return "Reserved or example email domains are not allowed. Use an accessible email address.";
  }

  return "";
}

function Login() {
  const navigate = useNavigate();
  const { login, loading } = useAuth();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    const normalizedEmail = email.trim().toLowerCase();
    const emailError = getBlockedEmailReason(normalizedEmail);

    if (emailError) {
      setError(emailError);
      return;
    }

    try {
      const data = await login(normalizedEmail, password);

      // Redirect according to the authenticated role.
      if (data.user.role === "admin") {
        navigate("/admin");
      } else if (data.user.role === "recruiter") {
        navigate("/recruiter");
      } else {
        navigate("/");
      }
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Login failed. Please check your credentials."
      );
    }
  };

  return (
    <div className="auth-container">
      <form className="auth-form" onSubmit={handleSubmit}>
        <h2>Welcome Back</h2>
        <p>Login to your CareerPilot account</p>

        {error && <p className="auth-error">{error}</p>}

        <label>Email</label>
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="you@domain.com"
          required
        />

        <label>Password</label>
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Enter your password"
          required
        />

        <button type="submit" disabled={loading}>
          {loading ? "Logging in..." : "Login"}
        </button>

        <p>
          Don't have an account? <Link to="/register">Register</Link>
        </p>
      </form>
    </div>
  );
}

export default Login;