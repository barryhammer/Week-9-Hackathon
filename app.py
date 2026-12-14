import time
import streamlit as st

from src.upload import save_uploaded_file
from src.chunking import clean_text, chunk_text
from src.summarizer import load_model, summarize
from src.mock_search import mock_search

@st.cache_resource
def get_summarizer():
    """Load the tokenizer and model once and cache them."""
    return load_model()

st.title("Document Search App")

# ---------- 1. Upload ----------
uploaded_file = st.file_uploader("Upload your document", type=["pdf", "docx", "txt"])
if uploaded_file is not None:
    saved_path = save_uploaded_file(uploaded_file)

    # TEMPORARY: read .txt directly until the extraction function is ready
    if saved_path.suffix.lower() == ".txt":
        text = saved_path.read_text(encoding="utf-8")
        chunks = chunk_text(clean_text(text), source=uploaded_file.name)
        st.session_state["chunks"] = chunks
        st.success(f"{uploaded_file.name} uploaded: {len(chunks)} chunks created.")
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


