from pathlib import Path
from sentence_transformers import SentenceTransformer

# 1. Read the text file and split into chunks (e.g., non-empty lines)
text = Path("sample_handbook.txt").read_text(encoding="utf-8")
chunks = [line.strip() for line in text.splitlines() if line.strip()]

# 2. Load the model and generate embeddings
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
embeddings = model.encode(chunks)

print(f"Encoded {len(chunks)} chunks with shape: {embeddings.shape}")

"""
# 1. Load the Word document and extract non-empty paragraphs
doc = Document("handbook.docx")
chunks = [p.text.strip() for p in doc.paragraphs if p.text.strip()]

# 2. Load the model and generate embeddings
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
embeddings = model.encode(chunks)

print(f"Encoded {len(chunks)} paragraphs with shape: {embeddings.shape}")
"""