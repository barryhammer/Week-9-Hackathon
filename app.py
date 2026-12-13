import streamlit as st
from src.upload import save_uploaded_file

st.title("Document Search App")
uploaded_file = st.file_uploader("Upload your document", type=["pdf", "txt"])
if uploaded_file is not None:
    saved_path = save_uploaded_file(uploaded_file)
    st.success(f"File {saved_path} uploaded successfully!")