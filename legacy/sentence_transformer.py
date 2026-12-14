from pathlib import Path
from sentence_transformers import SentenceTransformer, util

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

# Display the first five text chunks and their embeddings.
for i in range(min(5, len(chunks))):
    print(f"\nChunk {i + 1}:")
    print(chunks[i])

    # Display the first 10 numerical values of each embedding.
    print("Embedding:", embeddings[i][:10])

    # Display the total number of dimensions.
    print("Dimensions:", len(embeddings[i]))

# Ask the user a question about the document.
query = input("\nEnter a question about the handbook: ")

'''
Input:
What are the working hours?

Output:
Most relevant results:

Similarity score: 0.6547
Chunk number: 27
Text: The standard working week is 37.5 hours, usually spread over five days. We do

Similarity score: 0.6243
Chunk number: 26
Text: 2. WORKING HOURS AND REMOTE WORK

Similarity score: 0.6243
Chunk number: 6
Text: 2. Working Hours and Remote Work

Similarity score: 0.5575
Chunk number: 29
Text: available during our core hours, from 10:00 to 15:00 local time, Monday to

Similarity score: 0.5231
Chunk number: 116
Text: We take workload seriously. If you regularly work more than 40 hours per week,
'''

# Convert the user's question into an embedding.
query_embedding = model.encode(query)

# Calculate the cosine similarity between the question
# and each of the document embeddings.
scores = util.cos_sim(query_embedding, embeddings)[0]

# Retrieve the five chunks with the highest similarity scores.
top_results = scores.topk(k=min(5, len(chunks)))

# Display the most relevant results.
print("\nMost relevant results:")

for score, index in zip(top_results.values, top_results.indices):

    print(f"\nSimilarity score: {score.item():.4f}")
    print(f"Chunk number: {index.item() + 1}")
    print(f"Text: {chunks[index.item()]}")

"""
# 1. Load the Word document and extract non-empty paragraphs
doc = Document("handbook.docx")
chunks = [p.text.strip() for p in doc.paragraphs if p.text.strip()]

# 2. Load the model and generate embeddings
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
embeddings = model.encode(chunks)

print(f"Encoded {len(chunks)} paragraphs with shape: {embeddings.shape}")
"""