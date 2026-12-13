from pathlib import Path
from sentence_transformers import SentenceTransformer

# Locate the text file in the same directory as this Python script.
file_path = Path(__file__).resolve().parent / "sample_handbook.txt"

# Check that the sample file exists.
if not file_path.is_file():
    raise FileNotFoundError(f"File not found: {file_path}")

# 1. Read the text file and split into chunks (e.g., non-empty lines).
text = file_path.read_text(encoding="utf-8")
chunks = [line.strip() for line in text.splitlines() if line.strip()]

print(f"Found {len(chunks)} chunks of text.")

# 2. Load the model and generate embeddings.
# Explicitly use the CPU rather than a GPU.
print("Loading the Sentence Transformer model...")

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2",
    device="cpu"
)

print("Generating embeddings...")

# Convert the text chunks into numerical vectors.
embeddings = model.encode(
    chunks,
    batch_size=4,
    show_progress_bar=True
)

# Display the number and dimensions of the embeddings.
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