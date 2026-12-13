# Week 9 Hackathon Number 2 
## Collaborators: 
* Barry Hammer
* Yehoudit Bellahsen

### Define Scope & Document Types
Decision - start with plain text, then work up to PDF and Word if we have time.
### Outline a high level ingestion workflow
Upload → Text Extraction → Embedding → Vector Store → Query Interface → Summarization → Output

![Completed](https://img.shields.io/badge/Status-Completed-green)

## Implement Document Ingestion & Text Extraction
* Get sample document - Completed by Yehoudit
![Completed](https://img.shields.io/badge/Status-Completed-green)>**Completed by Yehoudit** * First, set up file upload endpoints (e.g., in a simple Flask or Streamlit app).
![Completed](https://img.shields.io/badge/Status-Completed-green)>**Completed by Barry** * Then, use a library like PyPDF2 or python-docx to extract raw text from each document.
  
![Version 1](https://img.shields.io/badge/Version-1-red): Text to be retrieved from .txt file. Will update to .docx functionality when project is complete.

![Completed](https://img.shields.io/badge/Status-Completed-green)

## Split & Preprocess Text
* First, segment the extracted text into manageable chunks (e.g., 200–500 tokens per chunk). - Yehoudit
![Completed](https://img.shields.io/badge/Status-Completed-green)>**Completed by Barry** * Then, clean and normalize each chunk (remove headers, footers, whitespace). - Barry

## Generate Embeddings
* First, load a sentence-transformer model (e.g., all-MiniLM-L6-v2). - Barry
* Then, compute embeddings for each text chunk.

## Build & Populate the Vector Database

* First, initialize FAISS or Pinecone index with CPU-friendly settings.
* Then, insert your chunk embeddings and keep metadata (document ID, chunk index).

## Create the Search Interface
* First, build a query input form in your app.
* Then, on query submission: embed the query, search the vector store for top‑k chunks, and return the most relevant ones.

## Summarize Retrieved Content
* First, load a summarization model (e.g., BART-base or t5-small).
* Then, pass the concatenated top‑k chunks into the summarizer to produce a concise summary.

## valuate Search & Summarization
* First, assemble a test set of queries with ground‑truth relevant passages and summaries.
* Then, compute:
    ** Search: precision@k, recall@k
    ** Summarization: BLEU, ROUGE, perplexity

## Optimize for CPU & Scale
* First, ensure batch embedding and summarization with small batch sizes (2–4).
* Then, disable large FAISS features (e.g., IVF) and subsample documents if needed.

## (Bonus) Automate New Document Processing
* First, set up a file-watcher or message queue to detect new uploads.
* Then, trigger your ingestion → embedding → indexing pipeline automatically.

## Document & Reflect
* First, write a summary of your system architecture and component choices.
* Then, analyze search accuracy, summarization quality, and CPU performance trade‑offs.