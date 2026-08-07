import os
import sys

# Add current directory to python path
sys.path.append(os.path.dirname(__file__))

from utils import load_all_documents
from vector_store import build_vector_store

def main():
    print("=" * 60)
    print("      BUILDING FAISS VECTOR DATABASE FOR MEDICAL AI")
    print("=" * 60)

    # Locate Data directory relative to project root
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    data_dir = os.path.join(project_root, "Data")

    print(f"Data Directory: {data_dir}")
    if not os.path.exists(data_dir):
        print(f"Error: Data directory not found at {data_dir}")
        sys.exit(1)

    print("Step 1: Loading & parsing CSV ground truth documents...")
    documents = load_all_documents(data_dir)
    print(f"Loaded {len(documents)} total documents ({len([d for d in documents if d['document_type']=='bill'])} bills, {len([d for d in documents if d['document_type']=='discharge_summary'])} discharge summaries).")

    if not documents:
        print("Error: No documents loaded.")
        sys.exit(1)

    print("\nStep 2: Creating embeddings and building FAISS index...")
    build_vector_store(documents)

    print("\nSUCCESS: Vector database built and saved to backend/faiss_index/")
    print("=" * 60)

if __name__ == "__main__":
    main()
