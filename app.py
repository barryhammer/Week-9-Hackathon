import time
import streamlit as st

from src.upload import save_uploaded_file
from src.chunking import clean_text, chunk_text
from src.summarizer import load_model, summarize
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
    

# ---------- 2. Question ----------

if "chunks" in st.session_state:

    question = st.text_input("Ask a question about your document")
    search_clicked = st.button("Search")

    if search_clicked :
        if question.strip() == "":
            st.warning("Please enter a valid question.")
        else:    
            chunks = st.session_state["chunks"]
            results = mock_search(question, chunks)
            st.subheader("Relevant passages")    
            for result in results:
                with st.expander(f"{result['source']} - chunk {result['chunk_id']}(score: {result['score']:.2f})"):
                    st.write(result["text"])
              
        
            tokenizer, model = get_summarizer()

            concatenated_text = " ".join(result["text"] for result in results)
            with st.spinner("Generating summary..."):
                start = time.perf_counter()
                summary =  summarize(concatenated_text, tokenizer, model, num_beams=1)
                duration = time.perf_counter() - start
            
            st.subheader("Summary :")
            st.write(summary)
            st.caption(f"Summary generated in {duration:.1f} seconds")
else:
    st.info("Upload a document to start asking questions.")       


