from pathlib import Path

def check_extension(file_path):
    # Extract the file extension and convert it to lowercase
    ext = Path(file_path).suffix.lower()

    if ext == ".txt":
        return "Text file"
    elif ext in {".docx", ".doc"}:
        return "Word document"
    else:
        return "Other file type"


# Ask the user to enter a filename
file_name = input("Please enter the filename: ").strip()

# Locate the file in the same directory as main.py
file_path = Path(__file__).resolve().parent / file_name

# Check whether the file exists
if not file_path.is_file():
    print("Error: File not found.")

else:
    # Identify the file type
    file_type = check_extension(file_path)

    if file_type == "Text file":
        from archive.text_parser import parse_text

        print("Running text parser...")
        result = parse_text(file_path)
        print(result)

    elif file_type == "Word document":
        from legacy.word_parser import parse_word

        print("Running Word parser...")
        result = parse_word(file_path)
        print(result)

    else:
        print("Error: Unsupported file type.")