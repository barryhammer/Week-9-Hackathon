from pathlib import Path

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
# TODO 6 : n'afficher la suite QUE si des chunks existent dans st.session_state
#          indice : if "chunks" in st.session_state:

    # TODO 7 : un champ de question (st.text_input) et un bouton (st.button)

    # TODO 8 : si le bouton est cliqué et que la question n'est pas vide :
    #          - appeler mock_search(question, chunks)
    #          - afficher chaque résultat dans un st.expander
    #            (titre : source + score, contenu : le texte du chunk)

    # TODO 9 : résumer les passages trouvés
    #          - récupérer tokenizer, model avec get_summarizer()
    #          - concaténer le texte des résultats (" ".join(...))
    #          - appeler summarize() à l'intérieur d'un "with st.spinner(...):"
    #          - afficher le résumé (st.subheader + st.write)