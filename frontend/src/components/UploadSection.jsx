import React, { useRef } from 'react';
import { UploadCloud, FileImage, CheckCircle, RefreshCw } from 'lucide-react';

export default function UploadSection({ onFileUpload, onSelectSample, isUploading, currentFile }) {
  const fileInputRef = useRef(null);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      onFileUpload(e.target.files[0]);
    }
  };

  const sampleDocs = [
    { name: 'med_doc_bill_100001_noisy.jpg', label: 'Sample Bill #100001', type: 'bill' },
    { name: 'med_doc_bill_100002_noisy.jpg', label: 'Sample Bill #100002', type: 'bill' },
    { name: 'med_doc_discharge_summary_200001_noisy.jpg', label: 'Discharge Summary #200001', type: 'discharge_summary' },
    { name: 'med_doc_discharge_summary_200002_noisy.jpg', label: 'Discharge Summary #200002', type: 'discharge_summary' }
  ];

  return (
    <div className="glass-card">
      <div className="card-header">
        <div className="card-title">
          <UploadCloud size={20} className="text-blue" />
          <span>Upload Medical Document</span>
        </div>
        {currentFile && (
          <span className="ocr-badge">
            <CheckCircle size={14} /> Active File: {currentFile.name}
          </span>
        )}
      </div>

      <input
        type="file"
        ref={fileInputRef}
        onChange={handleFileChange}
        accept="image/jpeg,image/jpg,image/png"
        style={{ display: 'none' }}
      />

      <div
        className="dropzone"
        onClick={() => fileInputRef.current?.click()}
      >
        <div className="upload-icon">
          {isUploading ? <RefreshCw className="animate-spin" size={28} /> : <FileImage size={28} />}
        </div>
        <div className="dropzone-text">
          {isUploading ? 'Extracting OCR Text...' : 'Drag and Drop or Click to Browse'}
        </div>
        <div className="dropzone-subtext">
          Supports JPG, JPEG, PNG medical bills & discharge summaries
        </div>
      </div>

      <div className="sample-docs-container">
        <div className="sample-docs-title">Or Test With Sample Dataset Image:</div>
        <div className="sample-buttons">
          {sampleDocs.map((sample) => (
            <button
              key={sample.name}
              className="btn-sample"
              onClick={() => onSelectSample(sample)}
            >
              {sample.label}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
