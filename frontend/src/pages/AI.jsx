import { useState } from "react";
import { api } from "../services/api";

export default function AI() {
  const [symptoms, setSymptoms] = useState("");
  const [result, setResult] = useState(null);
  const [skinResult, setSkinResult] = useState(null);
  const [skinFile, setSkinFile] = useState(null);
  const [error, setError] = useState("");
  async function assess(e) {
    e.preventDefault(); setError("");
    try {
      const list = symptoms.split(",").map(x=>x.trim()).filter(Boolean);
      setResult(await api("/ai/symptoms", { method:"POST", body:JSON.stringify({symptoms:list}) }));
    } catch (err) { setError(err.message); }
  }
  async function assessSkin(e) {
    e.preventDefault(); setError("");
    const body = new FormData();
    body.append("image", skinFile);
    try {
      setSkinResult(await api("/ai/skin", { method:"POST", body }));
    } catch (err) { setError(err.message); }
  }
  return <>
    <header className="page-header"><div><span className="eyebrow">DECISION SUPPORT</span><h1>AI symptom assessment</h1><p>Preliminary information for supported symptom patterns.</p></div></header>
    {error && <div className="alert error">{error}</div>}
    <form className="panel" onSubmit={assess}><label>Symptoms (comma-separated)<input value={symptoms} onChange={e=>setSymptoms(e.target.value)} placeholder="vomiting, lethargy" required /></label><button className="primary">Assess symptoms</button></form>
    {result && <section className="panel result"><h2>Assessment</h2>{result.risk_assessment.map(x=><div className="risk-row" key={x.condition}><span>{x.condition}</span><strong>{Math.round(x.confidence*100)}%</strong></div>)}<div className="disclaimer">{result.disclaimer}</div></section>}
    <section className="panel"><h2>Skin image assessment</h2><p>Upload a clear, well-lit image. A trained checkpoint is required for disease classification.</p><form onSubmit={assessSkin}><input type="file" accept="image/jpeg,image/png,image/webp" onChange={e=>setSkinFile(e.target.files[0])} required /><button className="primary" disabled={!skinFile}>Analyze image</button></form>{skinResult && <div className="disclaimer">{skinResult.condition}. {skinResult.disclaimer}</div>}</section>
  </>;
}

