import React, { useState } from 'react';
import { ScanText, CheckCircle, Image as ImageIcon, Code } from 'lucide-react';

export default function OCRViewer({ ocrResult, previewUrl }) {
  const [activeTab, setActiveTab] = useState('text');

  if (!ocrResult) {
    return (
      <div className="glass-card">
        <div className="card-header">
          <div className="card-title">
            <ScanText size={20} />
            <span>OCR Extraction Viewer</span>
          </div>
        </div>
        <div style={{ color: 'var(--text-muted)', textAlign: 'center', padding: '2rem' }}>
          Upload a medical document image above to run PaddleOCR text extraction.
        </div>
      </div>
    );
  }

  return (
    <div className="glass-card">
      <div className="card-header">
        <div className="card-title">
          <ScanText size={20} />
          <span>Extracted OCR Data ({ocrResult.filename})</span>
        </div>
        <div className="ocr-badge">
          <CheckCircle size={14} />
          <span>Conf: {(ocrResult.confidence * 100).toFixed(1)}%</span>
        </div>
      </div>

      <div className="ocr-tabs">
        <button
          className={`ocr-tab ${activeTab === 'text' ? 'active' : ''}`}
          onClick={() => setActiveTab('text')}
        >
          Extracted Text ({ocrResult.word_count || 0} words)
        </button>
        <button
          className={`ocr-tab ${activeTab === 'image' ? 'active' : ''}`}
          onClick={() => setActiveTab('image')}
        >
          <ImageIcon size={14} style={{ marginRight: 4 }} /> Image Preview
        </button>
        <button
          className={`ocr-tab ${activeTab === 'json' ? 'active' : ''}`}
          onClick={() => setActiveTab('json')}
        >
          <Code size={14} style={{ marginRight: 4 }} /> Bounding Boxes
        </button>
      </div>

      {activeTab === 'text' && (
        <div className="ocr-text-box">
          {ocrResult.extracted_text || 'No text extracted.'}
        </div>
      )}

      {activeTab === 'image' && previewUrl && (
        <div className="image-preview-wrapper">
          <img src={previewUrl} alt="Medical Document Preview" className="preview-img" />
        </div>
      )}

      {activeTab === 'json' && (
        <div className="ocr-text-box">
          {JSON.stringify(ocrResult.bounding_boxes || [], null, 2)}
        </div>
      )}
    </div>
  );
}
