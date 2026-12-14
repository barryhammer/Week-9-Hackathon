# Import required libraries.
import faiss        # Creates, populates and searches the vector database.
import numpy as np  # Ensures embeddings are in the numerical format required by FAISS.

# Import modules for reading and processing the document.
from pathlib import Path                            # Locates and reads the handbook file.
from src.chunking import clean_text, chunk_text     # Cleans and splits the document into manageable chunks.


def build_index(embeddings):
    """Create a FAISS index and populate it with document embeddings."""

    # Convert embeddings into the format required by FAISS.
    embeddings = np.ascontiguousarray(
        embeddings, dtype=np.float32
    )

    # Check that embeddings have been provided.
    if embeddings.ndim != 2 or len(embeddings) == 0:
        raise ValueError("No valid document embeddings provided.")

    # Determine the number of dimensions in each embedding.
    dimensions = embeddings.shape[1]

    # Create a FAISS index using inner product similarity.
    # With normalized embeddings, this represents cosine similarity.
    index = faiss.IndexFlatIP(dimensions)

    # Add the document embeddings to the FAISS index.
    index.add(embeddings)

    print(f"FAISS index created with {index.ntotal} vectors.")
    print(f"Embedding dimensions: {dimensions}")

    return index

def search_index(
    index,
    query_embedding,
    chunks,
    k=3,
    threshold=0.3,
    debug=False
):
    """Search FAISS and return the most relevant document chunks."""

    # Check that the index contains vectors.
    if index.ntotal == 0:
        raise ValueError("The FAISS index is empty.")

    # Verify that the chunk and embedding counts match.
    if len(chunks) != index.ntotal:
        raise ValueError("Chunk and embedding counts do not match.")

    # Convert the query into the format required by FAISS.
    query_embedding = np.ascontiguousarray(
        query_embedding, dtype=np.float32
    )

    # Verify that the query has the correct dimensions.
    if query_embedding.shape != (1, index.d):
        raise ValueError("Invalid query embedding dimensions.")

    # Validate the number of requested results.
    if k < 1:
        raise ValueError("k must be at least 1.")

    # Avoid requesting more results than the index contains.
    k = min(k, index.ntotal)

    # Search the FAISS database.
    scores, indices = index.search(query_embedding, k)

    # Display debugging information only when enabled.
    if debug:

        print("\n--- FAISS DEBUG RESULTS ---")
        print(f"Similarity threshold: {threshold}")

        for score, chunk_index in zip(scores[0], indices[0]):

            if chunk_index != -1:
                print(f"\nChunk ID: {chunk_index}")
                print(f"Raw similarity score: {score:.4f}")
                print(f"Accepted: {score >= threshold}")
                print(f"Text: {chunks[chunk_index]['text']}")

        print("\n--- END DEBUG RESULTS ---")

    # Create a list to hold the search results.
    results = []

    # Match each vector to its original text chunk.
    for score, chunk_index in zip(scores[0], indices[0]):

        # Only return results that meet the similarity threshold.
        if chunk_index != -1 and score >= threshold:

            # Preserve the original chunk and its metadata.
            result = {
                **chunks[chunk_index],
                "score": float(score)
            }

            # FIX: Add the matching result to the results list.
            results.append(result)

    # FIX: Return all accepted search results.
    return results

    """
    Enable debugging whenever necessary.
    results = search_index(
        index, query_embedding, chunks, debug=True
    )
    """
   
"""
Legacy code - This code was originally written by ChatGPT with three hard coded chunks. 
if __name__ == "__main__":

    from src.embeddings import generate_embeddings, embed_query

    # Create sample text chunks for testing.
    chunks = [
        {
            "chunk_id": 0,
            "source": "sample_handbook.txt",
            "text": "The standard working week is 37.5 hours."
        },
        {
            "chunk_id": 1,
            "source": "sample_handbook.txt",
            "text": "Employees can request annual leave."
        },
        {
            "chunk_id": 2,
            "source": "sample_handbook.txt",
            "text": "Employees must follow workplace safety procedures."
        }
    ]

    # Generate embeddings for the sample chunks.
    embeddings = generate_embeddings(chunks)

    # Build and populate the FAISS index.
    index = build_index(embeddings)

    # Ask the user a question and remove unnecessary whitespace.
    query = input("\nEnter a question: ").strip()

    # Validate the user's input.
    if not query:
        print("Please enter a valid question.")
    else:
        # Convert the user's question into an embedding.
        query_embedding = embed_query(query)

    # Retrieve the three most relevant chunks.
    results = search_index(
        index, query_embedding, chunks, k=3
    )

    # Display the search results.
    if not results:
        print("Information not available.")
    else:
        print("\nMost relevant results:")

    for result in results:

        print(f"\nChunk ID: {result['chunk_id']}")
        print(f"Source: {result['source']}")
        print(f"Similarity score: {result['score']:.4f}")
        print(f"Text: {result['text']}")
"""

if __name__ == "__main__":

    print("Starting vector_store.py...", flush=True)

    from src.embeddings import generate_embeddings, embed_query

    print("Embedding module imported successfully.")

    # Locate the actual employee handbook.
    file_path = Path("data/samples/sample_handbook.txt")

    print(f"Reading document: {file_path}")

    # Read the document.
    text = file_path.read_text(encoding="utf-8")

    print("Document loaded successfully.")

    # Clean and split the document into chunks.
    chunks = chunk_text(
        clean_text(text),
        source=file_path.name,
        chunk_size=150,
        overlap=30
    )

    print(f"Created {len(chunks)} chunks.")

    # Generate embeddings.
    print("Generating embeddings...")
    embeddings = generate_embeddings(chunks)

    print(f"Embedding shape: {embeddings.shape}")

    # Build the FAISS index.
    print("Building FAISS index...")
    index = build_index(embeddings)

    # Ask the user a question.
    query = input("\nEnter a question: ").strip()

    if not query:
        print("Please enter a valid question.")

    else:

        # Convert the question into an embedding.
        print("Generating query embedding...")
        query_embedding = embed_query(query)

        # Search the FAISS index.
        # Set debug=True whenever debugging is required.
        print("Searching FAISS index...")

        results = search_index(
            index,
            query_embedding,
            chunks,
            k=3,
            threshold=0.3,
            debug=False
        )

        # Display the results.
        if not results:
            print("Information not available.")

        else:
            print("\nMost relevant results:")

            for result in results:
                print(f"\nChunk ID: {result['chunk_id']}")
                print(f"Source: {result['source']}")
                print(f"Similarity score: {result['score']:.4f}")
                print(f"Text: {result['text']}")