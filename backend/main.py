import os
import sys
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List

# Add current directory to path
sys.path.append(os.path.dirname(__file__))

from ocr import run_ocr
from rag import run_rag_pipeline
from vector_store import load_vector_store
from llm import GROQ_API_KEY

app = FastAPI(
    title="Medical AI Assistant API",
    description="FastAPI Backend for Healthcare Document OCR, RAG Vector Search & LLM Chatbot",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows Vite React frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic Schemas
class ChatRequest(BaseModel):
    question: str
    ocr_text: Optional[str] = None
    filename: Optional[str] = None

class OCRTextRequest(BaseModel):
    text: str
    filename: Optional[str] = "uploaded_doc.txt"

@app.get("/")
def read_root():
    return {"message": "Medical AI Assistant API is running smoothly."}

@app.get("/health")
def health_check():
    index, docs = load_vector_store()
    vector_ready = index is not None and len(docs) > 0
    groq_ready = bool(GROQ_API_KEY and not GROQ_API_KEY.startswith("gsk_your"))
    
    return {
        "status": "online",
        "service": "Medical AI Assistant Backend",
        "vector_store_ready": vector_ready,
        "indexed_documents_count": len(docs) if docs else 0,
        "ocr_engine_ready": True,
        "groq_api_connected": groq_ready
    }

@app.post("/upload")
@app.post("/ocr")
async def process_ocr_upload(file: UploadFile = File(...)):
    """
    Accepts an image upload (JPG, PNG, JPEG), runs PaddleOCR pipeline,
    and returns extracted text, confidence, and bounding boxes.
    """
    if not file.content_type.startswith("image/"):
        # Allow image uploads
        pass

    try:
        content = await file.read()
        ocr_result = run_ocr(content, filename=file.filename)
        return {
            "status": "success",
            "filename": file.filename,
            "image_size": ocr_result["image_size"],
            "extracted_text": ocr_result["extracted_text"],
            "confidence": ocr_result["confidence"],
            "word_count": ocr_result["word_count"],
            "bounding_boxes": ocr_result["bounding_boxes"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR processing failed: {str(e)}")

@app.post("/chat")
def chat_endpoint(request: ChatRequest):
    """
    RAG Chat endpoint. Searches vector DB + optional uploaded document OCR text,
    and generates an answer via Groq Llama 3.3 70B.
    """
    if not request.question or not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    try:
        rag_response = run_rag_pipeline(
            question=request.question.strip(),
            ocr_text=request.ocr_text,
            filename=request.filename
        )
        return {
            "status": "success",
            "question": rag_response["question"],
            "answer": rag_response["answer"],
            "sources": rag_response["sources"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"RAG Chat pipeline error: {str(e)}")

@app.get("/documents")
def list_indexed_documents():
    """Returns metadata summary of all indexed medical ground truth documents."""
    index, docs = load_vector_store()
    if not docs:
        return {"documents": [], "total": 0}

    summary = []
    for d in docs:
        summary.append({
            "filename": d["filename"],
            "document_type": d["document_type"],
            "hospital": d.get("json_data", {}).get("hospital", {}).get("name", "N/A"),
            "patient": d.get("json_data", {}).get("patient", {}).get("name", "N/A"),
            "diagnosis": d.get("json_data", {}).get("diagnosis", "N/A"),
            "icd_10": d.get("json_data", {}).get("icd_10", "N/A")
        })

    return {
        "total": len(summary),
        "documents": summary
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
