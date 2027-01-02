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

function Register() {
  const navigate = useNavigate();
  const { register, loading } = useAuth();

  const [name, setName] = useState("");
  const [role, setRole] = useState("candidate");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    const trimmedName = name.trim();
    const normalizedEmail = email.trim().toLowerCase();

    const emailError = getBlockedEmailReason(normalizedEmail);
    if (emailError) {
      setError(emailError);
      return;
    }

    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    if (password.length < 8) {
      setError("Password must contain at least 8 characters.");
      return;
    }

    try {
      await register(trimmedName, normalizedEmail, password, role);

      alert(role === "recruiter" ? "Account created. Sign in and submit your company profile for verification." : "Registration successful! Please login.");
      navigate("/login");
    } catch (err) {
      if (!err.response) {
        setError(
          "Cannot connect to the server. Please start the backend and try again."
        );
      } else {
        setError(
          err.response.data?.detail ||
            "Registration failed. Please try again."
        );
      }
    }
  };

  return (
    <div className="auth-container">
      <form className="auth-form" onSubmit={handleSubmit}>
        <h2>Create Account</h2>
        <p>Create a candidate or recruiter account.</p>

        <label htmlFor="account-role">Account type</label>
        <select id="account-role" value={role} onChange={(e) => setRole(e.target.value)}
          style={{ width: "100%", padding: 12, borderRadius: 6, border: "1px solid #ddd" }}>
          <option value="candidate">Candidate — prepare and apply for jobs</option>
          <option value="recruiter">Recruiter — publish jobs after verification</option>
        </select>
        {role === "recruiter" && <p>Company profile approval is required before posting jobs or reviewing applicants.</p>}

        {error && <p className="auth-error">{error}</p>}

        <label>Full Name</label>
        <input
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Enter your name"
          minLength={2}
          maxLength={100}
          required
        />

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
          placeholder="Minimum 8 characters"
          minLength={8}
          maxLength={72}
          required
        />

        <label>Confirm Password</label>
        <input
          type="password"
          value={confirmPassword}
          onChange={(e) => setConfirmPassword(e.target.value)}
          placeholder="Confirm your password"
          required
        />

        <button type="submit" disabled={loading}>
          {loading ? "Creating Account..." : "Register"}
        </button>

        <p>
          Already have an account? <Link to="/login">Login</Link>
        </p>
      </form>
    </div>
  );
}

export default Register;