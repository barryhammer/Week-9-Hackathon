# Direct answer: based on the sentence-level answer idea from vector_store.py
# (answer_question / split_sentences), adapted to search only the retrieved passages.

import re

import numpy as np

from src.embeddings import generate_embeddings
from src.vector_store import split_sentences

MIN_WORDS = 4  # shorter pieces are fragments like "3." or cut sentences


def clean_sentence(sentence):
    """Remove an uppercase section heading glued to the start of a sentence."""
    # e.g. "PAID LEAVE AND HOLIDAYS Full-time employees..." -> "Full-time employees..."
    return re.sub(r"^(?:[A-Z]{2,}\s+)+", "", sentence).strip()


def is_complete(sentence):
    """Keep only full sentences: capital letter at the start, punctuation at the end."""
    return (
        len(sentence.split()) >= MIN_WORDS
        and sentence[0].isupper()
        and sentence[-1] in ".!?"
        and not re.search(r"\b\d+\.$", sentence)  # table-of-contents piece like "... Holidays 4."
    )


def candidate_sentences(passages):
    """Split the retrieved passages into unique, complete sentences."""
    sentences = []
    for passage in passages:
        for sentence in split_sentences(passage):
            sentence = clean_sentence(sentence)
            if sentence and is_complete(sentence) and sentence not in sentences:
                sentences.append(sentence)
    return sentences


def find_best_sentence(query_embedding, passages):
    """Return the sentence of the passages closest to the question, with its score."""
    sentences = candidate_sentences(passages)
    if not sentences:
        return None, 0.0

    vectors = generate_embeddings([{"text": s} for s in sentences])
    scores = vectors @ query_embedding[0]  # cosine similarity (vectors are normalized)
    best = int(np.argmax(scores))
    return sentences[best], float(scores[best])