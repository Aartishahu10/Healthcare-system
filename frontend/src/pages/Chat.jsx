import { useState } from "react";
import { api } from "../services/api";

export default function Chat() {
  const [messages, setMessages] = useState([]);
  const [message, setMessage] = useState("");
  async function send(e) {
    e.preventDefault();
    const text = message.trim(); if (!text) return;
    setMessages(m=>[...m,{role:"user",text}]); setMessage("");
    const data = await api("/ai/chat",{method:"POST",body:JSON.stringify({message:text})});
    setMessages(m=>[...m,{role:"assistant",text:data.response}]);
  }
  return <>
    <header className="page-header"><div><span className="eyebrow">VETERINARY GUIDE</span><h1>Care chatbot</h1><p>General pet-care guidance, not a diagnosis.</p></div></header>
    <section className="chat-panel"><div className="chat-messages">{messages.map((m,i)=><div className={`bubble ${m.role}`} key={i}>{m.text}</div>)}</div><form onSubmit={send}><input value={message} onChange={e=>setMessage(e.target.value)} placeholder="Ask a general pet-care question…" /><button className="primary">Send</button></form></section>
  </>;
}

