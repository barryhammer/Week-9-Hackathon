from pathlib import Path

def check_extension(file_path):
    ext = Path(file_path).suffix.lower()
    
    if ext == ".txt":
        return "Text file"
    elif ext in {".docx", ".doc"}:
        return "Word document"
    else:
        return "Other file type"

print(check_extension("document.docx"))  # Output: Word document
