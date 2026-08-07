import os
import pickle
import numpy as np

INDEX_DIR = os.path.join(os.path.dirname(__file__), "faiss_index")
INDEX_FILE = os.path.join(INDEX_DIR, "index.faiss")
DOCS_FILE = os.path.join(INDEX_DIR, "documents.pkl")

_model = None
_index = None
_tfidf_vectorizer = None
_tfidf_matrix = None
_documents = []

def get_embedding_model():
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        except Exception:
            _model = False
    return _model

def build_vector_store(documents):
    """
    Builds a vector index from a list of document dicts.
    Uses Sentence Transformers + FAISS if available, or sklearn TF-IDF Vectorizer fallback.
    """
    print(f"Building vector database for {len(documents)} documents...")
    
    os.makedirs(INDEX_DIR, exist_ok=True)
    model = get_embedding_model()
    
    if model:
        try:
            import faiss
            texts = [doc["text"] for doc in documents]
            embeddings = model.encode(texts, show_progress_bar=True, normalize_embeddings=True)
            embeddings = np.array(embeddings).astype("float32")

            dimension = embeddings.shape[1]
            index = faiss.IndexFlatIP(dimension)
            index.add(embeddings)

            faiss.write_index(index, INDEX_FILE)
            with open(DOCS_FILE, "wb") as f:
                pickle.dump(documents, f)

            global _index, _documents
            _index = index
            _documents = documents
            print("FAISS vector index built successfully.")
            return index
        except Exception as e:
            print(f"FAISS indexing failed ({e}), falling back to TF-IDF vector space model.")

    # Lightweight TF-IDF Vectorizer Fallback
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        texts = [doc["text"] for doc in documents]
        vectorizer = TfidfVectorizer(stop_words='english')
        matrix = vectorizer.fit_transform(texts)

        with open(os.path.join(INDEX_DIR, "tfidf.pkl"), "wb") as f:
            pickle.dump((vectorizer, matrix, documents), f)

        global _tfidf_vectorizer, _tfidf_matrix
        _tfidf_vectorizer = vectorizer
        _tfidf_matrix = matrix
        _documents = documents
        print("TF-IDF Vector Space Index built successfully.")
        return True
    except Exception as e:
        print(f"Error building vector index: {e}")
        with open(DOCS_FILE, "wb") as f:
            pickle.dump(documents, f)
        _documents = documents
        return False

def load_vector_store():
    """Loads vector index from disk."""
    global _index, _documents, _tfidf_vectorizer, _tfidf_matrix
    if _documents:
        return _index, _documents

    docs_path = DOCS_FILE
    if os.path.exists(docs_path):
        with open(docs_path, "rb") as f:
            _documents = pickle.load(f)

    tfidf_path = os.path.join(INDEX_DIR, "tfidf.pkl")
    if os.path.exists(tfidf_path):
        with open(tfidf_path, "rb") as f:
            _tfidf_vectorizer, _tfidf_matrix, _documents = pickle.load(f)

    if os.path.exists(INDEX_FILE):
        try:
            import faiss
            _index = faiss.read_index(INDEX_FILE)
        except Exception:
            pass

    return _index, _documents

def search_similar_documents(query, top_k=3):
    """
    Searches vector store for top_k documents most similar to query.
    """
    _, docs = load_vector_store()
    if not docs:
        return []

    global _index, _model, _tfidf_vectorizer, _tfidf_matrix
    model = get_embedding_model()

    if _index is not None and model:
        try:
            query_vector = model.encode([query], normalize_embeddings=True).astype("float32")
            scores, indices = _index.search(query_vector, top_k)
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx < len(docs):
                    doc = docs[idx]
                    results.append({
                        "filename": doc["filename"],
                        "document_type": doc["document_type"],
                        "text": doc["text"],
                        "json_data": doc.get("json_data", {}),
                        "similarity_score": float(score)
                    })
            return results
        except Exception as e:
            print(f"FAISS search fallback: {e}")

    if _tfidf_vectorizer is not None and _tfidf_matrix is not None:
        from sklearn.metrics.pairwise import cosine_similarity
        query_vec = _tfidf_vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, _tfidf_matrix).flatten()
        top_indices = similarities.argsort()[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            doc = docs[idx]
            results.append({
                "filename": doc["filename"],
                "document_type": doc["document_type"],
                "text": doc["text"],
                "json_data": doc.get("json_data", {}),
                "similarity_score": float(similarities[idx])
            })
        return results

    # Simple Keyword Overlap Search Fallback
    q_words = set(query.lower().split())
    scored_docs = []
    for doc in docs:
        t_words = set(doc["text"].lower().split())
        overlap = len(q_words.intersection(t_words))
        scored_docs.append((overlap, doc))
    
    scored_docs.sort(key=lambda x: x[0], reverse=True)
    results = []
    for score, doc in scored_docs[:top_k]:
        results.append({
            "filename": doc["filename"],
            "document_type": doc["document_type"],
            "text": doc["text"],
            "json_data": doc.get("json_data", {}),
            "similarity_score": min(0.99, max(0.50, score / max(1, len(q_words))))
        })

    return results
