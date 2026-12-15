
# Week 9 Hackathon – Document Search and Summarization

## Curb Your Tokens

### Collaborators

* Barry Hammer
* Yehoudit Bellahsen

## Project Overview

This project is a CPU-friendly document search and
summarization application developed as part of the
Developers Institute Full-Stack Bootcamp.

The application allows users to upload a document,
ask questions about its contents, retrieve relevant
information and generate summaries using natural
language processing and machine learning models.

The project demonstrates the principles of
Retrieval-Augmented Generation (RAG) without requiring
a paid LLM API or dedicated GPU.

## Features

* Upload plain text (.txt), Word (.docx) and PDF documents.
* Extract, clean and normalize document text.
* Divide documents into overlapping chunks.
* Generate semantic embeddings using Sentence Transformers.
* Store and retrieve document vectors using FAISS.
* Ask multiple natural language questions.
* Retrieve relevant passages using semantic similarity.
* Present a direct answer extracted from retrieved text.
* Generate contextual summaries using T5-small.
* Display source passages and similarity scores.
* Report summary generation time.
* Handle empty and unsupported documents.
* Warn users when a confident answer cannot be found.

## System Architecture

The application processes documents using the following
workflow:

```mermaid
flowchart TD
    A[Document Upload] --> B[Text Extraction]
    B --> C[Text Cleaning]
    C --> D[Chunking]
    D --> E[Generate Embeddings]
    E --> F[FAISS Vector Index]
    G[User Question] --> H[Query Embedding]
    H --> I[Semantic Search]
    F --> I
    I --> J[Direct Answer Extraction]
    J --> K[Relevance Check]
    K -->|Relevant| L[T5-small Summarization]
    K -->|Low confidence| M[Warning and Closest Passages]
    L --> N[Answer, Summary and Sources]
```

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Web-based user interface |
| python-docx | Word document extraction |
| pypdf | PDF document extraction |
| Sentence Transformers | Semantic embeddings |
| all-MiniLM-L6-v2 | Embedding model |
| NumPy | Numerical and vector operations |
| FAISS | Vector indexing and similarity search |
| PyTorch | Machine learning framework |
| Hugging Face Transformers | Model loading and text generation |
| T5-small | Text summarization |
| ROUGE Score | Summary quality evaluation |

## Project Structure

```text
Week-9-Hackathon/
├── app.py
├── requirements.txt
├── README.md
├── Test_Plan_And_Report.md
├── data/
│   └── samples/
├── evaluation/
│   ├── evaluate_summarizer.py
│   └── summary_references.json
├── legacy/
└── src/
    ├── __init__.py
    ├── answer.py
    ├── chunking.py
    ├── embeddings.py
    ├── extraction.py
    ├── summarizer.py
    ├── upload.py
    └── vector_store.py
```

The legacy directory contains earlier prototypes retained
for reference. These files are not required to run the
final Streamlit application.

## Installation and Setup

Python 3.13 is recommended for this project.

Clone the repository:

```bash
git clone https://github.com/barryhammer/Week-9-Hackathon.git
cd Week-9-Hackathon
```

Create a virtual environment on Windows:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install and verify the required dependencies:

```powershell
python -m pip install -r requirements.txt
python -m pip check
```

## Running the Application

Start the Streamlit application:

```powershell
python -m streamlit run app.py
```

Open the following address in your browser:

http://localhost:8501

An internet connection may be required the first time
the embedding and summarization models are downloaded.

## Using the Application

1. Upload a supported document.
2. Wait for the document to be processed and indexed.
3. Enter a question about the document.
4. Press Enter or click Search.
5. Review the extracted answer and generated summary.
6. Expand the source passages to verify the information.
7. Enter another question or upload a different document.

Sample employee handbooks are available in the
`data/samples/` directory.

## Implementation Details

### Text Extraction and Preprocessing

The application uses file-specific extraction methods
for text, Word and PDF documents.

Extracted text is cleaned to remove page markers,
repeated lines and unnecessary whitespace.

### Chunking

| Setting | Value |
|---|---|
| Chunk size | 150 words |
| Chunk overlap | 30 words |

Overlapping chunks help preserve context between
adjacent document sections.

### Embeddings

The all-MiniLM-L6-v2 Sentence Transformer model
converts document chunks and user questions into
384-dimensional vectors.

Document embeddings are generated using a batch size
of four and normalized for similarity calculations.

### Vector Database

FAISS IndexFlatIP is used for exact inner-product search.

Because the embeddings are normalized, inner-product
scores correspond to cosine similarity.

The application retrieves up to three relevant chunks
for each question.

### Answer Extraction and Summarization

The application ranks candidate sentences from the
retrieved passages to identify a direct answer.

A minimum answer similarity threshold of 0.35 is used
as a basic relevance check.

T5-small generates a summary of the retrieved context.
The direct answer and generated summary are presented
separately so users can distinguish extracted source
information from AI-generated text.

## Evaluation

The summarization model was evaluated against reference
summaries using ROUGE-1, ROUGE-2 and ROUGE-L.

To run the evaluation:

```powershell
python -m evaluation.evaluate_summarizer
```

### Recorded Evaluation Results

| Metric | 1 Beam | 4 Beams |
|---|---:|---:|
| ROUGE-1 | 0.4682 | 0.4241 |
| ROUGE-2 | 0.2693 | 0.2632 |
| ROUGE-L | 0.3830 | 0.3717 |
| Average generation time | 2.3048 s | 5.2882 s |

Single-beam generation was selected for the Streamlit application because it was approximately 2.29 times faster on the recorded evaluation and achieved slightly higher ROUGE scores on this particular reference dataset.

These results are specific to the test dataset and execution environment.

Search accuracy was evaluated manually using questions
and expected answers from the sample employee handbook.

Formal Precision@k and Recall@k measurements, BLEU
and perplexity evaluation remain potential improvements.

## Testing

The project includes component, functional, integration and end-to-end testing.

See the [Test Plan and Execution Report](Test_Plan_And_Report.md) for detailed test cases, recorded results, evaluation metrics and known limitations.

## Responsible AI and Reliability

The application includes the following safeguards:

* Direct answers are extracted from retrieved document text.
* Low-confidence answers produce a warning.
* Original source passages remain available for verification.
* AI-generated summaries are identified as potentially
  containing errors.
* Unsupported and empty documents are handled.

These mechanisms reduce the risk of presenting irrelevant
or unsupported information but do not guarantee factual
accuracy or constitute a comprehensive ethical content
filter.

## Known Limitations

* Broad or ambiguous questions may not return useful answers.
* Semantic similarity does not guarantee factual relevance.
* AI-generated summaries may omit or misrepresent information.
* Scanned PDFs without embedded text require OCR, which is
  not implemented.
* Legacy Word (.doc) files are not supported.
* Long documents may lose context during chunking or
  summarization.
* Uploaded documents are processed individually.
* FAISS indexes are maintained in memory.
* The project is an educational prototype and is not
  intended for production use.

## Future Improvements

* Formal retrieval evaluation using Precision@k and Recall@k.
* Improved handling of broad and ambiguous questions.
* Improved relevance and confidence thresholds.
* OCR support for scanned PDFs.
* Multiple-document indexing.
* Persistent vector storage.
* Automated document processing.
* Additional automated tests.
* Improved privacy and uploaded-file management.

## Conclusion

This project demonstrates an end-to-end document search and summarization pipeline using lightweight machine learning models and CPU-friendly technologies.

It integrates document ingestion, preprocessing, embeddings, vector search, answer extraction, summarization, evaluation and a web-based interface into a single working educational prototype.

The project also demonstrates the importance of testing, source verification, performance measurement and recognizing the limitations of AI-generated content.
