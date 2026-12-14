from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

import re


MODEL_NAME = "t5-small"
# Numbered section headings like "2. WORKING HOURS AND REMOTE WORK "
HEADING_PATTERN = r"\b\d+\.\s+(?:[A-Z][A-Z&/\-]+\s+)+(?=[A-Z][a-z])"


def remove_headings(text):
    """Remove numbered uppercase section headings so they don't end up in the summary."""
    return re.sub(HEADING_PATTERN, "", text)



def load_model(model_name=MODEL_NAME):
    """Load the tokenizer and the summarization model."""
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
    return tokenizer, model


def summarize(text, tokenizer, model, max_length=120, min_length=30 ,num_beams=4 ,no_repeat_ngram_size=3):
    """Generate a short summary of the given text."""
    full_text = f"summarize: {remove_headings(text)}"
    
    inputs = tokenizer(full_text, return_tensors="pt", max_length=512, truncation=True)
    outputs = model.generate(
        **inputs, 
        max_length=max_length, 
        min_length=min_length, 
        num_beams=num_beams,
        no_repeat_ngram_size=no_repeat_ngram_size
    )
    summary = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return capitalize_sentences(remove_quotes(summary))



def capitalize_sentences(text):
    """Capitalize the first letter of each sentence."""
    sentences = re.split(r'(?<=[.!?]) +', text)
    capitalized_sentences = [s[:1].upper() + s[1:] for s in sentences]
    return ' '.join(capitalized_sentences)

def select_passages(texts, tokenizer, max_tokens=500):
    """Keep the passages, in order, as long as their total fits in max_tokens."""
    selected = []
    total = 0
    for text in texts:
        n_tokens = len(tokenizer.encode(text))
        if total + n_tokens > max_tokens:
            break

        selected.append(text)
        total += n_tokens
    return selected

def remove_quotes(text):
    return re.sub(r"(?<!\w)'|'(?!\w)", "", text)


if __name__ == "__main__":
    from chunking import clean_text, chunk_text

    with open("data/samples/sample_handbook.txt", encoding="utf-8") as f:
        chunks = chunk_text(clean_text(f.read()), source="sample_handbook.txt")

    tokenizer, model = load_model()
    print(summarize(chunks[1]["text"], tokenizer, model))