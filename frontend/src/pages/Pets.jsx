import { useEffect, useState } from "react";
import { api, download } from "../services/api";

export default function Pets() {
  const [pets, setPets] = useState([]);
  const [show, setShow] = useState(false);
  const [form, setForm] = useState({ name: "", species: "Dog", breed: "", date_of_birth: "" });
  const [error, setError] = useState("");
  async function load() { setPets(await api("/pets")); }
  useEffect(() => { load(); }, []);
  async function submit(e) {
    e.preventDefault(); setError("");
    try { await api("/pets", { method: "POST", body: JSON.stringify(form) }); setShow(false); load(); }
    catch (err) { setError(err.message); }
  }
  return <>
    <header className="page-header"><div><span className="eyebrow">PET PROFILES</span><h1>My pets</h1><p>Keep every pet profile and care detail organized.</p></div><button className="primary" onClick={() => setShow(true)}>Add pet</button></header>
    {error && <div className="alert error">{error}</div>}
    {show && <form className="panel form-grid" onSubmit={submit}>
      <label>Name<input value={form.name} onChange={e => setForm({...form,name:e.target.value})} required /></label>
      <label>Species<select value={form.species} onChange={e => setForm({...form,species:e.target.value})}><option>Dog</option><option>Cat</option><option>Bird</option><option>Other</option></select></label>
      <label>Breed<input value={form.breed} onChange={e => setForm({...form,breed:e.target.value})} /></label>
      <label>Date of birth<input type="date" value={form.date_of_birth} onChange={e => setForm({...form,date_of_birth:e.target.value})} /></label>
      <div className="form-actions"><button type="button" className="secondary" onClick={() => setShow(false)}>Cancel</button><button className="primary">Save pet</button></div>
    </form>}
    <section className="pet-grid">{pets.map(p => <article className="pet-card" key={p.id}><div className="pet-avatar">{p.name[0]}</div><h2>{p.name}</h2><p>{p.breed || p.species}</p><span>{p.species}</span><button className="link-button" onClick={() => download(`/pets/${p.id}/report.pdf`, `${p.name}-medical-report.pdf`)}>Download medical report</button></article>)}</section>
    {!pets.length && <div className="panel empty">Add your first pet to start managing healthcare.</div>}
  </>;
}

