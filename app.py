import time
import streamlit as st

from src.upload import save_uploaded_file
from src.chunking import clean_text, chunk_text
from src.summarizer import load_model, summarize, select_passages
from src.embeddings import generate_embeddings, embed_query
from src.vector_store import build_index, search_index
from src.answer import find_best_sentence

CHUNK_SIZE = 150
CHUNK_OVERLAP = 30
TOP_K = 3                 # number of passages returned by the search
MAX_SUMMARY_TOKENS = 500  # t5-small reads at most 512 tokens
MIN_ANSWER_SCORE = 0.35  # below this, the document probably doesn't answer the question

@st.cache_resource
def get_summarizer():
    """Load the tokenizer and model once and cache them."""
    return load_model()

def clear_document():
    """Forget the current document, its chunks and its FAISS index."""
    for key in ("chunks", "index", "file_key"):
        st.session_state.pop(key, None)

st.title("Document Search App")

# ---------- 1. Upload ----------
uploaded_file = st.file_uploader(
    "Upload your document",
    type=None,
    help="Only text (.txt) files are currently supported."
)

# Validate the uploaded file type.
if uploaded_file is not None:
    if Path(uploaded_file.name).suffix.lower() != ".txt":
        st.error(
            "The file type you used is not currently supported. "
            "Please only upload text (.txt) files."
        )
        uploaded_file = None
    else:
        st.warning("PDF and DOCX support is coming soon.")
    
# Settings for document chunking.
CHUNK_SIZE = 150
CHUNK_OVERLAP = 30

# ---------- Process uploaded document ----------

if uploaded_file is None:
    clear_document()
else:

    # name + size: detects a new file, even if it has the same name
    file_key = f"{uploaded_file.name}-{uploaded_file.size}"

    # Only process the document if it is new or changed.
    if st.session_state.get("file_key") != file_key:
        # new or changed file: clear old data first
        clear_document()
        st.session_state["file_key"] = file_key

        # Save the uploaded document.
        saved_path = save_uploaded_file(uploaded_file)

        # Read and clean the document.
        text = clean_text(saved_path.read_text(encoding="utf-8"))

        if not text:
            st.error("This document is empty.")

        else:
            # Split the document into chunks.
            chunks = chunk_text(
                text,
                source=uploaded_file.name,
                chunk_size=CHUNK_SIZE,
                overlap=CHUNK_OVERLAP
            )

            # Embeddings + FAISS index are built once per document
            with st.spinner("Indexing document..."):
                embeddings = generate_embeddings(chunks)
                index = build_index(embeddings, verbose=False)
            
            st.session_state["chunks"] = chunks
            st.session_state["index"] = index
            st.success(f"{uploaded_file.name} uploaded: {len(chunks)} chunks indexed.")
           

if "chunks" in st.session_state:
    st.caption(f"Current document: {uploaded_file.name} ({len(st.session_state['chunks'])} chunks)")

            # Generate embeddings and build the FAISS index.
            with st.spinner("Preparing document for search..."):
                embeddings = generate_embeddings(chunks)
                index = build_index(embeddings, verbose=False)

            # Save the document data and index in session state.
            st.session_state["chunks"] = chunks
            st.session_state["index"] = index
            st.session_state["file_key"] = file_key

            st.success(
                f"{uploaded_file.name} uploaded: "
                f"{len(chunks)} chunks created."
            )

# ---------- 2. Question ----------

if "chunks" in st.session_state:

    # Allow searches using either Enter or the Search button.
    with st.form(key="search_form", border=False):
        question = st.text_input("Ask a question about your document")
        search_clicked = st.form_submit_button("Search")

    if search_clicked:
        if not question.strip():
            st.warning("Please enter a valid question.")
        else:    
            # Retrieve the saved document chunks and FAISS index.
            chunks = st.session_state["chunks"]
           
            # Semantic search with FAISS (threshold=0: always keep the top results)
            query_embedding = embed_query(question)
            results = search_index(
                st.session_state["index"], query_embedding, chunks,
                k=TOP_K, threshold=0,
            )
                
            if not results:
                st.info("No relevant passages found.")
                st.stop()

            texts = [result["text"] for result in results]

            # 1. Direct answer: the sentence of the passages closest to the question
            answer, answer_score = find_best_sentence(query_embedding, texts)
            if not answer or answer_score < MIN_ANSWER_SCORE:
                st.warning(
                    "I couldn't find a clear answer to this question in the document. "
                    "The closest passages are shown below."
                )
                st.subheader("Sources")
                for result in results:
                    with st.expander(f"{result['source']} - chunk {result['chunk_id']} (score: {result['score']:.2f})"):
                        st.write(result["text"])
                st.stop()

            st.subheader("Answer")
            st.success(answer)
            st.caption(f"Exact sentence from {results[0]['source']} (similarity: {answer_score:.2f})")
    
            # 2. Summary of the retrieved passages (context)
            tokenizer, model = get_summarizer()
            selected = select_passages(texts, tokenizer, MAX_SUMMARY_TOKENS)
            concatenated_text = " ".join(selected)
            
            with st.spinner("Generating summary..."):
                start = time.perf_counter()
                # num_beams=1: same ROUGE scores as 4 but 1.6x faster on CPU (see evaluation/)
                summary = summarize(concatenated_text, tokenizer, model, num_beams=1)
                duration = time.perf_counter() - start
            
            st.subheader("Summary of the context:")
            st.write(summary)
            st.caption("⚠️ AI-generated summary: it may contain errors. Check the sources below.")
            st.caption(f"Summary generated in {duration:.1f} seconds")

            st.subheader("Sources")
            for result in results:
                title = (
                    f"{result['source']} - chunk {result['chunk_id']} "
                    f"(score: {result['score']:.2f})"
                )
                with st.expander(title):
                    st.write(result["text"])  
else:
    st.info("Upload a document to start asking questions.")       


