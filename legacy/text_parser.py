import re
from pathlib import Path

# 1. Read the raw file
# Locate the text file in the same directory as parser.py
file_path = Path(__file__).resolve().parent / "sample_handbook.txt"

with open(file_path, "r", encoding="utf-8") as file:
    raw_text = file.read()

# 2. Split the text whenever a numbered uppercase section header appears
# Looks for a newline, a number + period, and uppercase letters (e.g., "1. WELCOME TO BRIGHTLEAF")
pattern = r"\n(?=\d+\.\s+[A-Z\s]+\n)"
raw_sections = re.split(pattern, raw_text)

# 3. Clean and structure the chunks for your ML pipeline
ml_dataset = []

# Skip index 0 (which contains the title banner and Table of Contents)
for section in raw_sections[1:]:
    # Separate the first line (Title) from the rest of the text (Body)
    lines = section.strip().split("\n", 1)
    title = lines[0].strip()
    body = lines[1].strip() if len(lines) > 1 else ""
    
    # Fix hard line-wraps: replace single newlines with a space, 
    # but keep double newlines as paragraph breaks
    clean_body = re.sub(r"(?<!\n)\n(?!\n)", " ", body)
    
    ml_dataset.append({
        "section_title": title,
        "content": clean_body
    })

# Preview the extracted data
for item in ml_dataset:
    print(f"--- {item['section_title']} ---")
    print(item['content'][:120] + "...\n")

def parse_text(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        raw_text = file.read()

    # Add your existing text parsing logic here

    return raw_text