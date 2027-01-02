import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import Dashboard from "./pages/Dashboard";
import Interview from "./pages/Interview";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Resume from "./pages/Resume";
import CodingPractice from "./pages/CodingPractice";
import CompanyRoadmaps from "./pages/CompanyRoadmaps";
import Profile from "./pages/Profile";
import SkillAnalysis from "./pages/SkillAnalysis";
import JobRecommendations from "./pages/JobRecommendations";
import Notifications from "./pages/Notifications";
import RecruiterDashboard from "./pages/RecruiterDashboard";
import AdminDashboard from "./pages/AdminDashboard";

import ProtectedRoute from "./components/ProtectedRoute";
import MainLayout from "./layouts/MainLayout";

import PerformanceReport from "./pages/PerformanceReport";
import PreparationPlan from "./pages/PreparationPlan";

import "./App.css";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Public routes */}
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />

        {/* Protected candidate routes */}
        <Route element={<ProtectedRoute allowedRoles={["candidate"]} />}>
          <Route element={<MainLayout />}>
            <Route path="/" element={<Dashboard />} />
            <Route path="/profile" element={<Profile />} />
            <Route path="/interview" element={<Interview />} />
            <Route path="/resumes" element={<Resume />} />
            <Route path="/coding-practice" element={<CodingPractice />} />
            <Route path="/skill-analysis" element={<SkillAnalysis />} />
            <Route path="/jobs" element={<JobRecommendations />} />
            <Route path="/performance-report" element={<PerformanceReport />} />
            <Route path="/preparation-plan" element={<PreparationPlan />} />
          </Route>
        </Route>

        {/* Protected recruiter routes */}
        <Route element={<ProtectedRoute allowedRoles={["recruiter"]} />}>
          <Route element={<MainLayout />}>
            <Route path="/recruiter" element={<RecruiterDashboard />} />
          </Route>
        </Route>

        {/* Protected admin routes */}
        <Route element={<ProtectedRoute allowedRoles={["admin"]} />}>
          <Route element={<MainLayout />}>
            <Route path="/admin" element={<AdminDashboard />} />
          </Route>
        </Route>

        {/* Shared authenticated routes */}
        <Route
          element={
            <ProtectedRoute allowedRoles={["candidate", "admin"]} />
          }
        >
          <Route element={<MainLayout />}>
            <Route path="/company-roadmaps" element={<CompanyRoadmaps />} />
          </Route>
        </Route>

        <Route
          element={
            <ProtectedRoute
              allowedRoles={["candidate", "recruiter", "admin"]}
            />
          }
        >
          <Route element={<MainLayout />}>
            <Route path="/notifications" element={<Notifications />} />
          </Route>
        </Route>

        {/* Unknown routes */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
