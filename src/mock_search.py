def mock_search(query, chunks, k=3):
    """Temporary fake search: return the first k chunks with a fake score.

    Will be replaced by the real FAISS search.
    """
    return [{**chunk, "score": 0.9} for chunk in chunks[:k]]