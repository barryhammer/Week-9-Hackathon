import re
from collections import Counter
from pathlib import Path


def remove_page_markers(text):
    """Remove page markers like '--- Page 1 of 4 ---' or 'Page 2'."""
    page_pattern = r"^\s*-*\s*Page \d+( of \d+)?\s*-*\s*$"
    separator_pattern = r"^\s*[=\-_*]{3,}\s*$"
    text = re.sub(page_pattern, "", text, flags=re.MULTILINE)
    return re.sub(separator_pattern, "", text, flags=re.MULTILINE)


def remove_repeated_lines(text, min_count=3):
    """Remove lines that appear many times (headers, footers)."""
    lines = text.splitlines()
    counts = Counter(line.strip() for line in lines)
    kept = [
        line for line in lines
        if line.strip() == "" or counts[line.strip()] < min_count
    ]
    return "\n".join(kept)



def normalize_whitespace(text):
    """Replace multiple spaces and line breaks with a single space."""
    return re.sub(r"\s+", " ", text).strip()


def clean_text(text):
    """Remove noise (page markers, headers, extra whitespace) from extracted text."""
    text = remove_page_markers(text)
    text = remove_repeated_lines(text)
    text = normalize_whitespace(text)
    return text

def chunk_text(text, source, chunk_size=150, overlap=30):   # Reduced size because the MiniLM model may otherwise truncate longer chunks 
    """Split text into overlapping chunks of words.

    Returns a list of dicts: {"doc_id", "chunk_id", "text", "source"}.
    """
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    words = text.split()
    doc_id = Path(source).stem
    step = chunk_size - overlap
    chunks = []

    for start in range(0, len(words), step):
        chunk_words = words[start:start + chunk_size]
        chunks.append({
            "doc_id": doc_id,
            "chunk_id": len(chunks),
            "text": " ".join(chunk_words),
            "source": source,
        })
        if start + chunk_size >= len(words):
            break

    return chunks


if __name__ == "__main__":
    sample = "data/samples/sample_handbook.txt"
    with open(sample, encoding="utf-8") as f:
        raw = f.read()

    cleaned = clean_text(raw)
    chunks = chunk_text(cleaned, source=sample)

    print(f"{len(cleaned.split())} words -> {len(chunks)} chunks")
    for chunk in chunks:
        print(f"\n--- chunk {chunk['chunk_id']} ({len(chunk['text'].split())} words) ---")
        print(chunk["text"][:150], "...")