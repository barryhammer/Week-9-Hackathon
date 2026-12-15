# Text extraction for .txt, .docx and .pdf files.
# Based on the original parsers from the legacy folder:
# - Word: the paragraph logic (skip empty paragraphs and table-of-contents lines)
#   comes from word_parser.py; tables were added so their content is not lost.
# - File type detection with Path(...).suffix.lower() comes from main.py / file_checker.py,
#   turned into a dictionary that maps each extension to its extractor.
# - PDF support was added with pypdf.

from pathlib import Path

from docx import Document
from docx.table import Table
from pypdf import PdfReader


def extract_txt(path):
    """Read a plain text file."""
    return Path(path).read_text(encoding="utf-8")


def extract_docx(path):
    """Extract the text of a Word document, paragraphs and tables in reading order."""
    document = Document(path)
    lines = []

    for block in document.iter_inner_content():
        if isinstance(block, Table):
            for row in block.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if cells:
                    lines.append(" | ".join(cells))
            continue

        # Paragraph: keep the original word_parser.py logic
        text = block.text.strip()
        if not text:
            continue
        if block.style.name.startswith("TOC"):
            continue
        lines.append(text)

    return "\n".join(lines)


def extract_pdf(path):
    """Extract the text of a PDF, page by page."""
    reader = PdfReader(path)
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages)


EXTRACTORS = {
    ".txt": extract_txt,
    ".docx": extract_docx,
    ".pdf": extract_pdf,
}


def extract_text(path):
    """Return the text of a .txt, .docx or .pdf file."""
    path = Path(path)
    extension = path.suffix.lower()

    if extension not in EXTRACTORS:
        raise ValueError(f"Unsupported file type: {extension}")

    return EXTRACTORS[extension](path)


if __name__ == "__main__":
    for name in (
        "sample_handbook.txt",
        "Brightleaf_Employee_Handbook.docx",
        "Brightleaf_Employee_Handbook.pdf"
    ):
        text = extract_text(f"data/samples/{name}")
        print(f"{name}: {len(text.split())} words")
        print(text[:200], "\n")
