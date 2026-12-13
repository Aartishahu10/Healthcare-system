import { useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import {
  CalendarDays,
  LayoutDashboard,
  MapPin,
  Menu,
  MessageCircle,
  PawPrint,
  ShieldCheck,
  Sparkles,
  Stethoscope,
  X,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Layout({ children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const links = [
    ["Overview", "/dashboard", LayoutDashboard],
    ["Pets", "/pets", PawPrint],
    ["Appointments", "/appointments", CalendarDays],
    ["Nearby Clinics", "/nearby-clinics", MapPin],
    ["AI Assessment", "/ai", Sparkles],
    ["Chat", "/chat", MessageCircle],
  ];
  if (user?.role === "admin") links.push(["Admin", "/admin", ShieldCheck]);

  function signOut() {
    logout();
    navigate("/login");
  }

  return (
    <div className="app-shell">
      <aside className={`sidebar ${sidebarOpen ? "open" : ""}`}>
        <div className="brand">
          <span className="brand-mark"><Stethoscope size={20} aria-hidden="true" /></span>
          <span>Healthcare system</span>
          <button className="sidebar-close" onClick={() => setSidebarOpen(false)} aria-label="Close navigation">
            <X size={20} aria-hidden="true" />
          </button>
        </div>
        <nav aria-label="Main navigation">
          {links.map(([label, to, Icon]) => (
            <NavLink key={to} to={to} onClick={() => setSidebarOpen(false)}>
              <Icon size={18} aria-hidden="true" /> {label}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-user"><strong>{user?.full_name}</strong><small>{user?.role}</small>
          <button className="link-button" onClick={signOut}>Sign out</button>
        </div>
      </aside>
      <div className="workspace">
        <header className="topbar">
          <button className="menu-button" onClick={() => setSidebarOpen(true)} aria-label="Open navigation">
            <Menu size={22} aria-hidden="true" />
          </button>
          <div className="topbar-location"><MapPin size={18} aria-hidden="true" /> Nagpur, Maharashtra</div>
          <div className="topbar-profile">
            <span>{user?.full_name}</span>
            <strong>{user?.role}</strong>
          </div>
        </header>
        <main className="main-content">{children}</main>
      </div>
    </div>
  );
}

