import { useEffect, useState } from "react";
import { api } from "../services/api";
import { useAuth } from "../context/AuthContext";

export default function Dashboard() {
  const { user } = useAuth();
  const [pets, setPets] = useState([]);
  const [appointments, setAppointments] = useState([]);
  useEffect(() => {
    Promise.all([api("/pets"), api("/appointments")]).then(([p, a]) => { setPets(p); setAppointments(a); });
  }, []);
  return (
    <>
      <header className="page-header"><div><span className="eyebrow">WORKSPACE</span><h1>Good day, {user?.full_name?.split(" ")[0]}</h1><p>Here is the latest overview of your veterinary care.</p></div></header>
      <section className="stat-grid">
        <article><span>Pets</span><strong>{pets.length}</strong><small>Active profiles</small></article>
        <article><span>Appointments</span><strong>{appointments.length}</strong><small>All statuses</small></article>
        <article><span>Upcoming</span><strong>{appointments.filter(a => a.status !== "completed").length}</strong><small>Needs attention</small></article>
      </section>
      <section className="panel"><div className="panel-head"><h2>Recent appointments</h2></div>
        {appointments.length ? <div className="table-wrap"><table><thead><tr><th>Pet</th><th>Doctor</th><th>Date</th><th>Status</th></tr></thead><tbody>
          {appointments.slice(0, 5).map(a => <tr key={a.id}><td>{a.pet_name}</td><td>{a.doctor_name}</td><td>{new Date(a.scheduled_at).toLocaleString()}</td><td><span className={`status ${a.status}`}>{a.status}</span></td></tr>)}
        </tbody></table></div> : <p className="empty">No appointments yet.</p>}
      </section>
    </>
  );
}

