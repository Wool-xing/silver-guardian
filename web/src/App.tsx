import { useEffect } from "react";
import { Routes, Route, Navigate, useNavigate } from "react-router-dom";
import { auth } from "./api";
import Layout from "./components/Layout";
import ErrorBoundary from "./components/ErrorBoundary";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import ElderDetail from "./pages/ElderDetail";
import SafetyCenter from "./pages/SafetyCenter";
import TaskCenter from "./pages/TaskCenter";
import Health from "./pages/Health";
import FamilyManagement from "./pages/FamilyManagement";
import Settings from "./pages/Settings";
import PrivacyPolicy from "./pages/PrivacyPolicy";
import TermsOfService from "./pages/TermsOfService";
import NotFound from "./pages/NotFound";

function Guard({ children }: { children: React.ReactNode }) {
  if (!auth.isLoggedIn()) return <Navigate to="/login" replace />;
  return <Layout><ErrorBoundary>{children}</ErrorBoundary></Layout>;
}

export default function App() {
  const nav = useNavigate();
  useEffect(() => {
    const handler = () => nav("/login");
    window.addEventListener("auth:logout", handler);
    return () => window.removeEventListener("auth:logout", handler);
  }, [nav]);

  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/" element={<Guard><Dashboard /></Guard>} />
      <Route path="/elders/:id" element={<Guard><ElderDetail /></Guard>} />
      <Route path="/safety" element={<Guard><SafetyCenter /></Guard>} />
      <Route path="/tasks" element={<Guard><TaskCenter /></Guard>} />
      <Route path="/health" element={<Guard><Health /></Guard>} />
      <Route path="/family" element={<Guard><FamilyManagement /></Guard>} />
      <Route path="/settings" element={<Guard><Settings /></Guard>} />
      <Route path="/privacy" element={<Guard><PrivacyPolicy /></Guard>} />
      <Route path="/terms" element={<Guard><TermsOfService /></Guard>} />
      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}
