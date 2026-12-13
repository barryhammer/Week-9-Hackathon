import docx

doc = docx.Document("sample_handbook.docx")

# Extract all paragraphs (including headings)
for para in doc.paragraphs:
    if para.text:  # Skip empty lines
        print(f"[{para.style.name}] {para.text}")

# Extract data from tables
for table in doc.tables:
    for row in table.rows:
        row_data = [cell.text.strip() for cell in row.cells]
        print(row_data)
