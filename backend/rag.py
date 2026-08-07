from vector_store import search_similar_documents
from llm import generate_medical_answer

def run_rag_pipeline(question, ocr_text=None, filename=None, top_k=3):
    """
    Executes RAG pipeline combining uploaded image OCR text + FAISS vector search context + Groq Llama 3.3 70B.
    """
    retrieved_docs = search_similar_documents(question, top_k=top_k)

    context_blocks = []
    sources = []

    # 1. Add current uploaded image OCR text if provided
    if ocr_text and ocr_text.strip():
        uploaded_source_name = filename if filename else "Uploaded Document (OCR)"
        context_blocks.append(f"--- CURRENT UPLOADED DOCUMENT OCR ({uploaded_source_name}) ---\n{ocr_text.strip()}")
        sources.append({
            "filename": uploaded_source_name,
            "document_type": "uploaded_ocr",
            "similarity_score": 1.0,
            "confidence": 0.95,
            "is_current_upload": True
        })

    # 2. Add retrieved documents from FAISS vector store
    for idx, doc in enumerate(retrieved_docs):
        fname = doc["filename"]
        dtype = doc["document_type"]
        score = doc["similarity_score"]
        
        context_blocks.append(f"--- RETRIEVED KNOWLEDGE BASE RECORD {idx+1} ({fname} | {dtype.upper()}) ---\n{doc['text']}")
        sources.append({
            "filename": fname,
            "document_type": dtype,
            "similarity_score": round(score, 4),
            "confidence": round(min(0.99, max(0.60, score)), 2),
            "is_current_upload": False
        })

    combined_context = "\n\n".join(context_blocks) if context_blocks else "No relevant medical context found."

    # 3. Call LLM to generate response
    answer = generate_medical_answer(question, combined_context, sources_info=sources)

    return {
        "question": question,
        "answer": answer,
        "sources": sources,
        "context_used_length": len(combined_context)
    }
