from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)   # Decorator, Prevents the model from being reloaded for every question during the same process.
def load_embedding_model():
    """Load the model once and reuse it for documents and questions."""
    return SentenceTransformer(MODEL_NAME, device="cpu")    # Runs the model on your laptop's CPU.


def generate_embeddings(chunks):
    """Convert the text in each chunk dictionary into a vector."""

    if not chunks:
        raise ValueError("No document chunks were provided.")

    texts = [chunk["text"] for chunk in chunks] # Extracts the actual text from the dictionaries produced by existing chunking module.
    model = load_embedding_model()

    # Normalize vectors for cosine similarity with FAISS.
    embeddings = model.encode(
        texts,
        batch_size=4,               # Processes document chunks in small batches to reduce memory requirements.
        convert_to_numpy=True,      # Returns the vectors as NumPy arrays.
        normalize_embeddings=True,  # Normalizes vectors for cosine similarity searches using FAISS's inner-product index.
        show_progress_bar=False,
    )

    # FAISS expects a two-dimensional float32 array.
    return np.ascontiguousarray(embeddings, dtype=np.float32)   # Ensures compatibility with FAISS.


def embed_query(query):
    """Convert a single question into a FAISS-compatible vector."""

    if not query.strip():
        raise ValueError("Please enter a question.")

    model = load_embedding_model()

    # Passing a list keeps the result two-dimensional.
    embedding = model.encode(
        [query.strip()],
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    return np.ascontiguousarray(embedding, dtype=np.float32)


if __name__ == "__main__":

    # Test with the same dictionary format as src/chunking.py.
    chunks = [
        {"text": "The standard working week is 37.5 hours."},
        {"text": "Employees can request annual leave."},
    ]

    document_vectors = generate_embeddings(chunks)
    query_vector = embed_query("What are the working hours?")

    print("Document embeddings:", document_vectors.shape)
    print("Query embedding:", query_vector.shape)