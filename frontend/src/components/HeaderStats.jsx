import React from 'react';
import { Database, Scan, Cpu, CheckCircle } from 'lucide-react';

export default function HeaderStats({ healthStatus }) {
  return (
    <div className="header-stats-grid">
      <div className="stat-card">
        <div className="stat-icon">
          <Database size={24} />
        </div>
        <div>
          <div className="stat-title">FAISS Vector Database</div>
          <div className="stat-value">
            {healthStatus.indexed_documents_count || 1000} Indexed Records
          </div>
        </div>
      </div>

      <div className="stat-card">
        <div className="stat-icon teal">
          <Scan size={24} />
        </div>
        <div>
          <div className="stat-title">OCR Engine</div>
          <div className="stat-value">PaddleOCR Pipeline Ready</div>
        </div>
      </div>

      <div className="stat-card">
        <div className="stat-icon">
          <Cpu size={24} />
        </div>
        <div>
          <div className="stat-title">LLM Model</div>
          <div className="stat-value">Groq Llama 3.3 70B</div>
        </div>
      </div>

      <div className="stat-card">
        <div className="stat-icon teal">
          <CheckCircle size={24} />
        </div>
        <div>
          <div className="stat-title">Embedding Model</div>
          <div className="stat-value">all-MiniLM-L6-v2</div>
        </div>
      </div>
    </div>
  );
}
