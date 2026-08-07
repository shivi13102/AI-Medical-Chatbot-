# 🏥 Patient Health AI Assistant (OCR + RAG)

> **Empowering Patients to Understand Their Medical Bills & Discharge Summaries**  
> *A full-stack, demo-ready Medical AI Assistant built using PaddleOCR, FAISS Vector Search, Groq Llama 3.3 70B, and a modern hospital-themed React Dashboard.*

---

## 📌 Project Overview

Navigating healthcare documents—such as complex medical bills, itemized hospital charges, and clinical discharge summaries—can be confusing and stressful for patients. 

**Patient Health AI Assistant** solves this by providing an intuitive, patient-centered chatbot that:
- 📄 **Extracts text instantly** from uploaded medical bill images and discharge summaries using **PaddleOCR**.
- 🔍 **Indexes and searches** a 1,000-document medical ground-truth knowledge base using **FAISS vector embeddings** (`sentence-transformers/all-MiniLM-L6-v2`).
- 🤖 **Answers patient questions in simple terms** using **Groq Llama 3.3 70B Versatile**, explaining diagnosis codes (ICD-10), procedure costs, prescribed medications, and out-of-pocket billing totals.
- 📌 **Cites exact source files and similarity confidence scores** for full transparency and zero hallucination.

---

## 🏗 System Architecture

```text
[ Patient / User ]
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│               React Frontend (Vite)                     │
│  - Modern Hospital Glassmorphism Theme (Vanilla CSS)    │
│  - 1-Click Patient Question Chips                       │
│  - Live OCR Document & Bounding Box Viewer              │
│  - Citation & Source Transparency Badges                │
└──────────────────────────┬──────────────────────────────┘
                           │  HTTP / REST API (Axios)
                           ▼
┌─────────────────────────────────────────────────────────┐
│               FastAPI Backend Server                    │
│  - GET  /health                                         │
│  - POST /ocr & /upload (PaddleOCR Pipeline)             │
│  - POST /chat (RAG Retriever + Groq Engine)             │
│  - GET  /documents                                      │
└──────────────┬───────────────────────────┬──────────────┘
               │                           │
               ▼                           ▼
┌─────────────────────────────┐ ┌─────────────────────────┐
│      PaddleOCR Engine       │ │    FAISS Vector Store   │
│  - Text Extraction          │ │  - 1,000 Medical Docs   │
│  - Confidence Scoring       │ │  - MiniLM-L6 Embeddings │
│  - Bounding Box Polygon Map │ │  - Top-3 Retrieval      │
└─────────────────────────────┘ └────────────┬────────────┘
                                             │
                                             ▼
                                ┌─────────────────────────┐
                                │   Groq Llama 3.3 70B    │
                                │  - Patient Persona      │
                                │  - Zero Hallucinations  │
                                │  - Empathetic Summary   │
                                └─────────────────────────┘
```

---

## 📊 Dataset Breakdown

The project indexes a dataset of **1,000 medical document images** paired with ground truth annotations in CSV format:

```text
Data/
├── bills/                              # 500 scanned medical bill JPEG images (1654 × 2339 px)
│   ├── med_doc_bill_100001_noisy.jpg
│   └── ...
├── discharge_summaries/                # 500 scanned discharge summary JPEG images (1654 × 2339 px)
│   ├── med_doc_discharge_summary_200001_noisy.jpg
│   └── ...
├── medical_bills_ground_truth.csv      # Ground truth CSV for bills (500 rows)
└── discharge_summaries_ground_truth.csv # Ground truth CSV for summaries (500 rows)
```

### Ground Truth CSV & JSON Schema
Each row in the CSV contains `filename`, `document_type`, and a nested `json_data` object:

```json
{
  "hospital": {
    "name": "Christian Medical College (CMC)",
    "address": "Vellore, Tamil Nadu",
    "npi": "1958473029"
  },
  "patient": {
    "name": "Vikram Reddy",
    "dob": "1982-09-30",
    "mrn": "MRN-3920184"
  },
  "diagnosis": "Osteoarthritis of Knee",
  "icd_10": "M17.9",
  "hospital_course": "Admitted for severe knee exacerbation...",
  "procedures": [
    { "desc": "IV Therapy", "cpt": "0260", "price": 144 },
    { "desc": "X-Ray Knee", "cpt": "73562", "price": 121 }
  ],
  "medications": [ "Meloxicam 15mg PO Daily", "Ibuprofen 800mg" ],
  "insurance": "Star Health and Allied Insurance",
  "financials": {
    "total_charges": 265,
    "insurance_adjustment": 189,
    "patient_responsibility": 76
  }
}
```

---

## 🛠 Tech Stack

### Frontend
- **Framework**: React 18 + Vite
- **Icons**: Lucide React
- **HTTP Client**: Axios
- **Styling**: Vanilla CSS3 (Custom Hospital Design Tokens, Glassmorphism, Responsive CSS Flex/Grid)

### Backend
- **Framework**: FastAPI + Uvicorn
- **OCR Engine**: PaddleOCR + OpenCV + PIL
- **Vector Search**: FAISS (`faiss-cpu`) + TF-IDF fallback
- **Embeddings**: `sentence-transformers/all-MiniLM-L6-v2`
- **LLM API**: Groq API (`llama-3.3-70b-versatile`)
- **Data Processing**: Pandas, NumPy, Python-dotenv

---

## 🚀 Quick Start Guide

### Prerequisites
- Python 3.10 or 3.11
- Node.js v18+ and npm

### 1. Backend Setup

```bash
# Navigate to project root
cd "e:/SEMESTER RESULTS/SEMESTER SUBJECTS/7th SEMESTER/HEALTHCARE ANALYTICS/PROJECT"

# Install Python requirements
pip install -r backend/requirements.txt

# (Optional) Add your Groq API Key in backend/.env
# GROQ_API_KEY=gsk_your_groq_api_key_here

# Step 1: Build the FAISS Vector Index (1,000 documents)
python backend/build_index.py

# Step 2: Launch FastAPI Server
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

FastAPI server runs at **`http://127.0.0.1:8000`**.

### 2. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install Node dependencies
npm install

# Launch Vite Dev Server
npm run dev
```

Open **`http://localhost:5173/`** in your browser.

---

## 🔌 API Reference

| Endpoint | Method | Payload / Params | Description |
| :--- | :--- | :--- | :--- |
| `/health` | `GET` | None | Returns backend status, vector DB document count, and engine health |
| `/ocr` or `/upload` | `POST` | `multipart/form-data` (file) | Extracts text, confidence, and bounding boxes via PaddleOCR |
| `/chat` | `POST` | `{"question": "...", "ocr_text": "...", "filename": "..."}` | RAG pipeline query returning patient answer + source citations |
| `/documents` | `GET` | None | Lists metadata summary of all 1,000 indexed ground truth documents |

---

## 💡 Example Patient Queries

Try these 1-click patient questions directly in the dashboard:

- 💬 *"Explain my diagnosis in simple terms"*
- 💬 *"How much do I need to pay?"*
- 💬 *"What medications do I need to take?"*
- 💬 *"What procedures was I billed for?"*
- 💬 *"Who is listed as the patient?"*
- 💬 *"Which hospital generated this bill?"*
- 💬 *"Summarize my medical record"*

---

## 📂 Project Folder Structure

```text
PROJECT/
├── README.md
├── Data/
│   ├── bills/
│   ├── discharge_summaries/
│   ├── medical_bills_ground_truth.csv
│   └── discharge_summaries_ground_truth.csv
├── backend/
│   ├── main.py                             # FastAPI routes & endpoints
│   ├── build_index.py                      # Vector database builder script
│   ├── rag.py                              # RAG search + LLM orchestrator
│   ├── ocr.py                              # PaddleOCR text extractor
│   ├── llm.py                              # Groq Llama 3.3 70B engine (Patient Persona)
│   ├── vector_store.py                     # FAISS & TF-IDF similarity search
│   ├── utils.py                            # Document text formatting utilities
│   ├── requirements.txt                    # Backend dependencies
│   └── .env                                # Environment variables
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── App.css                         # Modern Hospital Vanilla CSS Theme
        ├── components/                     # Navbar, Sidebar, HeaderStats, Chatbot, OCRViewer, SourceCitations
        └── pages/
            └── Dashboard.jsx               # Main Dashboard Grid
```
