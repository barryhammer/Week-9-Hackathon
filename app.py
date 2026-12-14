import time
import streamlit as st

from src.upload import save_uploaded_file
from src.chunking import clean_text, chunk_text
from src.summarizer import load_model, summarize, select_passages
# from src.mock_search import mock_search - Removing to prevent mock searches
from pathlib import Path

# Functions for generating document and query embeddings.
from src.embeddings import generate_embeddings, embed_query

# Functions for building and searching the FAISS database.
from src.vector_store import build_index, search_index


@st.cache_resource
def get_summarizer():
    """Load the tokenizer and model once and cache them."""
    return load_model()

st.title("Document Search App")

CHUNK_SIZE = 150
CHUNK_OVERLAP = 30
MAX_SUMMARY_TOKENS = 500  # t5-small reads at most 512 tokens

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
    # Clear previous document data.
    st.session_state.pop("chunks", None)
    st.session_state.pop("index", None)
    st.session_state.pop("file_key", None)

else:
    # Identify the currently uploaded file.
    file_key = f"{uploaded_file.name}-{uploaded_file.size}"

    # Only process the document if it is new or changed.
    if st.session_state.get("file_key") != file_key:

        # Remove previous document data.
        st.session_state.pop("chunks", None)
        st.session_state.pop("index", None)
        st.session_state.pop("file_key", None)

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
        if question.strip() == "":
            st.warning("Please enter a valid question.")
        else:    
            # Retrieve the saved document chunks and FAISS index.
            chunks = st.session_state["chunks"]
            index = st.session_state["index"]

            # Convert the user's question into an embedding.
            query_embedding = embed_query(question)

            # Search the actual FAISS database.
            results = search_index(
                index,
                query_embedding,
                chunks,
                k=3,
                threshold=0.25, # Changed from 0.4, as some results were not being properly identified as relevant to the search.
                debug=True
            )

            # Stop processing if no relevant results were found.
            if not results:
                st.warning("Information not available in the uploaded document.")
                st.stop()
            st.subheader("Relevant passages")    
            for result in results:
                with st.expander(f"{result['source']} - chunk {result['chunk_id']}(score: {result['score']:.2f})"):
                    st.write(result["text"])
              
        
            tokenizer, model = get_summarizer()

            texts = [result["text"] for result in results]
            selected = select_passages(texts, tokenizer, MAX_SUMMARY_TOKENS)
            concatenated_text = " ".join(selected)
            
            with st.spinner("Generating summary..."):
                start = time.perf_counter()
                # num_beams=1: same ROUGE scores as 4 but 1.6x faster on CPU (see evaluation/)
                summary =  summarize(concatenated_text, tokenizer, model, num_beams=1)
                duration = time.perf_counter() - start
            
            st.subheader("Summary :")
            st.write(summary)
            st.caption(f"Summary generated in {duration:.1f} seconds")
else:
    st.info("Upload a document to start asking questions.")       


