import { Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";
import Layout from "./components/Layout";
import Auth from "./pages/Auth";
import Dashboard from "./pages/Dashboard";
import Pets from "./pages/Pets";
import Appointments from "./pages/Appointments";
import AI from "./pages/AI";
import Chat from "./pages/Chat";
import Admin from "./pages/Admin";
import NearbyClinics from "./pages/NearbyClinics";

function Workspace({ children }) {
  return <ProtectedRoute><Layout>{children}</Layout></ProtectedRoute>;
}

function RootRedirect() {
  const { user, loading } = useAuth();
  if (loading) return <div className="loading">Loading…</div>;
  return <Navigate to={user ? "/dashboard" : "/login"} replace />;
}

export default function App() {
  return <AuthProvider><Routes>
    <Route path="/" element={<RootRedirect />} />
    <Route path="/login" element={<Auth mode="login" />} />
    <Route path="/register" element={<Auth mode="register" />} />
    <Route path="/dashboard" element={<Workspace><Dashboard /></Workspace>} />
    <Route path="/pets" element={<Workspace><Pets /></Workspace>} />
    <Route path="/appointments" element={<Workspace><Appointments /></Workspace>} />
    <Route path="/ai" element={<Workspace><AI /></Workspace>} />
    <Route path="/chat" element={<Workspace><Chat /></Workspace>} />
    <Route path="/admin" element={<Workspace><Admin /></Workspace>} />
    <Route path="/nearby-clinics" element={<Workspace><NearbyClinics /></Workspace>} />
    <Route path="*" element={<Navigate to="/" replace />} />
  </Routes></AuthProvider>;
}

