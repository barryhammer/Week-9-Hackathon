import streamlit as st

st.title("Document Search App")
uploaded_file = st.file_uploader("Upload your document", type=["pdf", "txt"])
if uploaded_file is not None:
    st.success(f"File {uploaded_file.name} uploaded successfully!")