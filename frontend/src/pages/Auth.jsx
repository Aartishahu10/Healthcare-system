import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { HeartPulse, PawPrint } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

export default function Auth({ mode }) {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    email: "", password: "", full_name: "", role: "owner",
    specialization: "", license_number: ""
  });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  function update(e) { setForm({ ...form, [e.target.name]: e.target.value }); }

  async function submit(e) {
    e.preventDefault();
    setBusy(true); setError("");
    try {
      if (mode === "login") {
        await login(form.email, form.password);
      } else {
        await api("/auth/register", { method: "POST", body: JSON.stringify(form) });
        await login(form.email, form.password);
      }
      navigate("/dashboard");
    } catch (err) { setError(err.message); }
    finally { setBusy(false); }
  }

  return (
    <div className="auth-page">
      <section className="auth-hero">
        <div className="brand">
          <span className="brand-mark"><HeartPulse size={21} aria-hidden="true" /></span>
          <span>Healthcare system</span>
        </div>
        <h1>Thoughtful veterinary care, connected.</h1>
        <p>Manage pets, appointments, records, and AI-assisted insights in one secure workspace.</p>
        <div className="auth-photo-grid">
          <img
            className="auth-photo-main"
            src="https://images.unsplash.com/photo-1558788353-f76d92427f16?auto=format&fit=crop&w=1100&q=82"
            alt="Healthy dog receiving attentive veterinary care"
            loading="eager"
            fetchPriority="high"
          />
          <img
            className="auth-photo-secondary"
            src="https://images.unsplash.com/photo-1574158622682-e40e69881006?auto=format&fit=crop&w=520&q=82"
            alt="Cat looking calmly at the camera"
            loading="lazy"
          />
        </div>
      </section>
      <section className="auth-card">
        <div className="auth-card-icon" aria-hidden="true">
          {mode === "login" ? <HeartPulse size={28} /> : <PawPrint size={28} />}
        </div>
        <h2>{mode === "login" ? "Welcome back" : "Create your account"}</h2>
        <p>{mode === "login" ? "Sign in to continue" : "Join the veterinary care network"}</p>
        {error && <div className="alert error" role="alert">{error}</div>}
        <form onSubmit={submit}>
          {mode === "register" && <>
            <label>Full name<input name="full_name" value={form.full_name} onChange={update} required /></label>
            <label>Account type<select name="role" value={form.role} onChange={update}>
              <option value="owner">Pet owner</option><option value="doctor">Veterinarian</option>
            </select></label>
            {form.role === "doctor" && <>
              <label>Specialization<input name="specialization" value={form.specialization} onChange={update} required /></label>
              <label>License number<input name="license_number" value={form.license_number} onChange={update} required /></label>
            </>}
          </>}
          <label>Email<input name="email" type="email" value={form.email} onChange={update} required /></label>
          <label>Password<input name="password" type="password" minLength="8" value={form.password} onChange={update} required /></label>
          <button className="primary" disabled={busy}>{busy ? "Please wait…" : mode === "login" ? "Sign in" : "Create account"}</button>
        </form>
        <button className="link-button auth-switch" onClick={() => navigate(mode === "login" ? "/register" : "/login")}>
          {mode === "login" ? "New here? Create an account" : "Already registered? Sign in"}
        </button>
      </section>
    </div>
  );
}

