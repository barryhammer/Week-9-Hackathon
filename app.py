import time
import streamlit as st

from src.upload import save_uploaded_file
from src.chunking import clean_text, chunk_text
from src.summarizer import load_model, summarize, select_passages
from src.mock_search import mock_search


@st.cache_resource
def get_summarizer():
    """Load the tokenizer and model once and cache them."""
    return load_model()

st.title("Document Search App")

CHUNK_SIZE = 150
CHUNK_OVERLAP = 30
MAX_SUMMARY_TOKENS = 500  # t5-small reads at most 512 tokens

# ---------- 1. Upload ----------
uploaded_file = st.file_uploader("Upload your document", type=["txt"])
if uploaded_file is None:
    st.session_state.pop("chunks", None)
    st.session_state.pop("file_key", None)
else:
    # name + size: detects a new file, even if it has the same name
    file_key = f"{uploaded_file.name}-{uploaded_file.size}"

    if st.session_state.get("file_key") != file_key:
        # new or changed file: clear old data first
        st.session_state.pop("chunks", None)
        st.session_state["file_key"] = file_key

        saved_path = save_uploaded_file(uploaded_file)
        text = clean_text(saved_path.read_text(encoding="utf-8"))

        if not text:
            st.error("This document is empty.")
        else:
            chunks = chunk_text(
                text,
                source=uploaded_file.name,
                chunk_size=CHUNK_SIZE,
                overlap=CHUNK_OVERLAP,
            )
            st.session_state["chunks"] = chunks
            st.success(f"{uploaded_file.name} uploaded: {len(chunks)} chunks created.")

if "chunks" in st.session_state:
    st.caption(f"Current document: {uploaded_file.name} ({len(st.session_state['chunks'])} chunks)")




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


