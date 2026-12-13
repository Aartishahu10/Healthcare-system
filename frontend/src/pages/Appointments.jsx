import { useEffect, useState } from "react";
import { api } from "../services/api";

export default function Appointments() {
  const [items, setItems] = useState([]);
  const [pets, setPets] = useState([]);
  const [doctors, setDoctors] = useState([]);
  const [form, setForm] = useState({ pet_id: "", doctor_id: "", scheduled_at: "", reason: "" });
  const [message, setMessage] = useState("");
  async function load() {
    const [appointments, petList, doctorList] = await Promise.all([
      api("/appointments"), api("/pets"), api("/doctors")
    ]);
    setItems(appointments); setPets(petList); setDoctors(doctorList);
  }
  useEffect(() => { load(); }, []);
  async function submit(e) {
    e.preventDefault();
    try {
      await api("/appointments", { method:"POST", body:JSON.stringify({...form, pet_id:+form.pet_id, doctor_id:+form.doctor_id}) });
      setMessage("Appointment request submitted.");
      load();
    } catch (err) { setMessage(err.message); }
  }
  return <>
    <header className="page-header"><div><span className="eyebrow">CARE SCHEDULE</span><h1>Appointments</h1><p>Book and monitor veterinary visits.</p></div></header>
    {message && <div className="alert">{message}</div>}
    <form className="panel form-grid" onSubmit={submit}>
      <label>Pet<select value={form.pet_id} onChange={e=>setForm({...form,pet_id:e.target.value})} required><option value="">Select pet</option>{pets.map(p=><option key={p.id} value={p.id}>{p.name}</option>)}</select></label>
      <label>Doctor<select value={form.doctor_id} onChange={e=>setForm({...form,doctor_id:e.target.value})} required><option value="">Select doctor</option>{doctors.map(d=><option key={d.id} value={d.id}>{d.full_name} - {d.specialization}</option>)}</select></label>
      <label>Date and time<input type="datetime-local" value={form.scheduled_at} onChange={e=>setForm({...form,scheduled_at:e.target.value})} required /></label>
      <label>Reason<input value={form.reason} onChange={e=>setForm({...form,reason:e.target.value})} required /></label>
      <div className="form-actions"><button className="primary">Request appointment</button></div>
    </form>
    <section className="panel"><h2>Schedule</h2><div className="table-wrap"><table><thead><tr><th>Pet</th><th>Doctor</th><th>Date</th><th>Reason</th><th>Status</th></tr></thead><tbody>{items.map(a=><tr key={a.id}><td>{a.pet_name}</td><td>{a.doctor_name}</td><td>{new Date(a.scheduled_at).toLocaleString()}</td><td>{a.reason}</td><td><span className={`status ${a.status}`}>{a.status}</span></td></tr>)}</tbody></table></div></section>
  </>;
}

