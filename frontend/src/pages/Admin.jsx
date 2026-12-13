import { useEffect, useState } from "react";
import { api } from "../services/api";

export default function Admin() {
  const [analytics, setAnalytics] = useState(null);
  const [users, setUsers] = useState([]);
  useEffect(() => {
    Promise.all([api("/admin/analytics"), api("/admin/users")]).then(([a, u]) => {
      setAnalytics(a); setUsers(u);
    });
  }, []);
  if (!analytics) return <div className="loading">Loading analytics…</div>;
  return <>
    <header className="page-header"><div><span className="eyebrow">ADMINISTRATION</span><h1>Platform analytics</h1><p>Operational overview and user activity.</p></div></header>
    <section className="stat-grid">
      <article><span>Users</span><strong>{analytics.users}</strong><small>Registered accounts</small></article>
      <article><span>Pets</span><strong>{analytics.pets}</strong><small>Profiles managed</small></article>
      <article><span>Appointments</span><strong>{analytics.appointments}</strong><small>Total requests</small></article>
    </section>
    <section className="panel"><h2>Appointment status</h2>{analytics.appointments_by_status.map(x=><div className="risk-row" key={x.status}><span>{x.status}</span><strong>{x.count}</strong></div>)}</section>
    <section className="panel"><h2>Users</h2><div className="table-wrap"><table><thead><tr><th>Name</th><th>Email</th><th>Role</th><th>Active</th></tr></thead><tbody>{users.map(u=><tr key={u.id}><td>{u.full_name}</td><td>{u.email}</td><td>{u.role}</td><td>{u.is_active ? "Yes" : "No"}</td></tr>)}</tbody></table></div></section>
  </>;
}
