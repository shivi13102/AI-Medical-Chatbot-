import React from 'react';
import { Heart, ShieldCheck, Cpu, HeartPulse } from 'lucide-react';

export default function Navbar({ healthStatus }) {
  return (
    <nav className="navbar">
      <div className="nav-brand">
        <div className="brand-icon-wrapper">
          <HeartPulse className="heartbeat-icon" size={24} />
        </div>
        <div>
          <div className="brand-title">Patient Health AI Assistant</div>
          <div className="brand-subtitle">Understand Your Medical Bills & Discharge Summaries</div>
        </div>
      </div>

      <div className="nav-status">
        <div className={`status-badge ${healthStatus.status === 'online' ? 'online' : ''}`}>
          <span className="pulse-dot"></span>
          <span>Patient Portal: ONLINE</span>
        </div>

        <div className="status-badge online">
          <Cpu size={14} />
          <span>Groq Llama 3.3 70B AI</span>
        </div>
      </div>
    </nav>
  );
}
