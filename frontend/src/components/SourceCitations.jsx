import React from 'react';
import { BookOpen, CheckCircle, FileText } from 'lucide-react';

export default function SourceCitations({ sources }) {
  if (!sources || sources.length === 0) return null;

  return (
    <div className="glass-card sources-card">
      <div className="card-header" style={{ marginBottom: '0.8rem', paddingBottom: '0.4rem' }}>
        <div className="card-title" style={{ fontSize: '0.95rem' }}>
          <BookOpen size={18} className="text-blue" />
          <span>Retrieved Source Citations ({sources.length})</span>
        </div>
      </div>

      <div className="source-items">
        {sources.map((src, i) => (
          <div key={i} className="source-item">
            <div className="source-header">
              <span className="source-title" title={src.filename}>
                <FileText size={14} style={{ marginRight: 4, inlineSize: 'auto' }} />
                {src.filename}
              </span>
              <span className="source-score">
                Score: {src.similarity_score ? (src.similarity_score * 100).toFixed(1) + '%' : '100%'}
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', color: 'var(--text-muted)', fontSize: '0.75rem' }}>
              <span>Type: <strong>{src.document_type.toUpperCase()}</strong></span>
              <span><CheckCircle size={12} inline style={{ color: '#10b981' }} /> Conf: {(src.confidence * 100).toFixed(0)}%</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
