from pathlib import Path


def save_uploaded_file(uploaded_file, upload_dir="data/uploads"):
    """Save a file uploaded with Streamlit to disk and return its path."""

    # Transform upload_dir (a text) in object Path
    upload_path = Path(upload_dir)
    

    # Create folder if doesn't exist yet
    upload_path.mkdir(parents=True, exist_ok=True)

    # Create the complete path = folder / filename 
    safe_name=Path(uploaded_file.name).name  # Keep only the file name to avoid writing outside the upload folder
    file_path = upload_path / safe_name

    # Open this path in write-binary mode and write the content of the uploaded file
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

   
    return file_path
