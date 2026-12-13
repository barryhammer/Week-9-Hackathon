import docx

doc = docx.Document("sample_handbook.docx")

extracted_lines = []

for para in doc.paragraphs:
    text = para.text.strip()
    if not text:
        continue
    
    # Optional: Skip Table of Contents lines
    if para.style.name.startswith("TOC"):
        continue
        
    extracted_lines.append(text)

full_text = "\n".join(extracted_lines)
print(full_text)