# Import required libraries.
import faiss        # Creates, populates and searches the vector database.
import numpy as np  # Ensures embeddings are in the numerical format required by FAISS.
import re           # Splits paragraphs into sentences and identifies overview questions.

# Import modules for reading and processing the document.
from pathlib import Path                            # Locates and reads the handbook file.
from src.chunking import clean_text, chunk_text     # Cleans and splits the document into manageable chunks.
from src.chunking import remove_page_markers, remove_repeated_lines


def build_index(embeddings, verbose=True):
    """Create a FAISS index and populate it with document embeddings."""

    # Convert embeddings into the format required by FAISS.
    embeddings = np.ascontiguousarray(
        embeddings, dtype=np.float32
    )

    # Check that embeddings have been provided.
    if embeddings.ndim != 2 or len(embeddings) == 0:
        raise ValueError("No valid document embeddings provided.")

    # Determine the number of dimensions in each embedding.
    dimensions = embeddings.shape[1]

    # Create a FAISS index using inner product similarity.
    # With normalized embeddings, this represents cosine similarity.
    index = faiss.IndexFlatIP(dimensions)

    # Add the document embeddings to the index.
    index.add(embeddings)

    if verbose:
        print(f"FAISS index created with {index.ntotal} vectors.")
        print(f"Embedding dimensions: {dimensions}")

    return index


def search_index(
    index,
    query_embedding,
    chunks,
    k=3,
    threshold=0.3,
    debug=False
):
    """Search FAISS and return the most relevant document chunks."""

    # Check that the index contains vectors.
    if index.ntotal == 0:
        raise ValueError("The FAISS index is empty.")

    # Verify that the chunk and embedding counts match.
    if len(chunks) != index.ntotal:
        raise ValueError("Chunk and embedding counts do not match.")

    # Convert the query into the format required by FAISS.
    query_embedding = np.ascontiguousarray(
        query_embedding, dtype=np.float32
    )

    # Verify that the query has the correct dimensions.
    if query_embedding.shape != (1, index.d):
        raise ValueError("Invalid query embedding dimensions.")

    # Validate the number of requested results.
    if k < 1:
        raise ValueError("k must be at least 1.")

    # Avoid requesting more results than the index contains.
    k = min(k, index.ntotal)

    # Search the FAISS database.
    scores, indices = index.search(query_embedding, k)

    # Display debugging information only when enabled.
    if debug:

        print("\n--- FAISS DEBUG RESULTS ---")
        print(f"Similarity threshold: {threshold}")

        for score, chunk_index in zip(scores[0], indices[0]):

            if chunk_index != -1:
                print(f"\nChunk ID: {chunk_index}")
                print(f"Raw similarity score: {score:.4f}")
                print(f"Accepted: {score >= threshold}")
                print(f"Text: {chunks[chunk_index]['text']}")

        print("\n--- END DEBUG RESULTS ---")

    # Create a list to hold the search results.
    results = []

    # Match each vector to its original text chunk.
    for score, chunk_index in zip(scores[0], indices[0]):

        # Only return results that meet the similarity threshold.
        if chunk_index != -1 and score >= threshold:

            # Preserve the original chunk and its metadata.
            result = {
                **chunks[chunk_index],
                "score": float(score)
            }

            # FIX: Add the matching result to the results list.
            results.append(result)

    # FIX: Return all accepted search results.
    return results

    """
    Enable debugging whenever necessary.
    results = search_index(
        index, query_embedding, chunks, debug=True
    )
    """


"""
Legacy code - This code was originally written by ChatGPT with three hard coded chunks.
if __name__ == "__main__":

    from src.embeddings import generate_embeddings, embed_query

    # Create sample text chunks for testing.
    chunks = [
        {
            "chunk_id": 0,
            "source": "sample_handbook.txt",
            "text": "The standard working week is 37.5 hours."
        },
        {
            "chunk_id": 1,
            "source": "sample_handbook.txt",
            "text": "Employees can request annual leave."
        },
        {
            "chunk_id": 2,
            "source": "sample_handbook.txt",
            "text": "Employees must follow workplace safety procedures."
        }
    ]

    # Generate embeddings for the sample chunks.
    embeddings = generate_embeddings(chunks)

    # Build and populate the FAISS index.
    index = build_index(embeddings)

    # Ask the user a question and remove unnecessary whitespace.
    query = input("\\nEnter a question: ").strip()

    # Validate the user's input.
    if not query:
        print("Please enter a valid question.")
    else:
        # Convert the user's question into an embedding.
        query_embedding = embed_query(query)

    # Retrieve the three most relevant chunks.
    results = search_index(
        index, query_embedding, chunks, k=3
    )

    # Display the search results.
    if not results:
        print("Information not available.")
    else:
        print("\\nMost relevant results:")

    for result in results:

        print(f"\\nChunk ID: {result['chunk_id']}")
        print(f"Source: {result['source']}")
        print(f"Similarity score: {result['score']:.4f}")
        print(f"Text: {result['text']}")
"""


# NEW: Split on sentence-ending punctuation followed by whitespace.
# Decimal values such as 37.5 are not split.
def split_sentences(text):
    """Return complete source sentences, without rewriting their content."""
    return [
        sentence.strip()
        for sentence in re.split(r'(?<=[.!?])\s+', text)
        if sentence.strip()
    ]


# Previous implementation retained below for reference.
# # NEW: Keep paragraphs separate rather than merging unrelated sections.
# def prepare_answer_chunks(text, source):
#     """Create paragraph-sized and sentence-sized records for FAISS."""
#     # Remove repeated headers and page markers before flattening whitespace.
#     text = remove_repeated_lines(remove_page_markers(text))
#     paragraphs = []
#     sentences = []
#     seen_sentences = set()
# 
#     for raw_paragraph in re.split(r'\n[ \t]*\n', text):
#         lines = [line.strip() for line in raw_paragraph.splitlines() if line.strip()]
# 
#         # Ignore the table of contents, standalone headings and version lines.
#         if not lines or lines[0].lower().startswith("table of contents"):
#             continue
#         lines = [
#             line for line in lines
#             if not re.fullmatch(r'\d+\.\s+[A-Z][A-Z\s&/\-]+', line)
#             and not line.lower().startswith("version ")
#             and line != "END OF DOCUMENT"
#             and not line.isupper()
#         ]
#         paragraph = clean_text(" ".join(lines))
# 
#         # Ignore fragments that contain no complete sentence.
#         if not paragraph or not re.search(r'[.!?]', paragraph):
#             continue
# 
#         # Reuse the existing chunking module for unusually long paragraphs.
#         # Normal handbook paragraphs remain intact.
#         # Keep sentence boundaries for ordinary paragraphs; for long ones,
#         # group complete sentences without splitting words or sentences.
#         source_sentences = split_sentences(paragraph)
#         groups = []
#         current = []
#         for sentence in source_sentences:
#             if current and len(" ".join(current + [sentence]).split()) > 150:
#                 groups.append(" ".join(current))
#                 current = []
#             current.append(sentence)
#         if current:
#             groups.append(" ".join(current))
# 
#         for group in groups:
#             # Obtain the same metadata structure as the existing chunker.
#             record = chunk_text(
#                 group, source=source,
#                 chunk_size=max(150, len(group.split())), overlap=30
#             )[0]
#             record["chunk_id"] = len(paragraphs)
#             paragraphs.append(record)
# 
#         # Build a separate index of unique, complete source sentences.
#         for sentence in source_sentences:
#             if sentence in seen_sentences:
#                 continue
#             seen_sentences.add(sentence)
#             sentences.append({
#                 "doc_id": Path(source).stem,
#                 "chunk_id": len(sentences),
#                 "source": source,
#                 "text": sentence
#             })
# 
#     return paragraphs, sentences

# Keep section headings as metadata instead of discarding their meaning.
def prepare_answer_chunks(text, source):
    """Build paragraph and sentence records, preserving their section context."""
    paragraphs, sentences = [], []
    section = ""
    pending = []
    in_contents = False

    def flush_paragraph():
        if not pending:
            return
        paragraph = clean_text(" ".join(pending))
        pending.clear()
        if not paragraph:
            return
        record = {
            "doc_id": Path(source).stem,
            "chunk_id": len(paragraphs),
            "source": source,
            "section": section,
            "text": paragraph,
        }
        paragraphs.append(record)
        for sentence in split_sentences(paragraph):
            sentences.append({**record, "chunk_id": len(sentences),
                              "paragraph_id": record["chunk_id"], "text": sentence})

    # Process the original lines so headings and paragraph breaks survive.
    for raw_line in remove_repeated_lines(text).splitlines():
        line = raw_line.strip()
        if not line:
            flush_paragraph()
            continue
        if line.lower().startswith("table of contents"):
            flush_paragraph()
            in_contents = True
            continue
        # Actual numbered headings are uppercase; TOC entries are title case.
        heading = re.fullmatch(r"(\d+)\.\s+(.+)", line)
        if heading and heading.group(2).isupper():
            flush_paragraph()
            section = heading.group(2)
            in_contents = False
            continue
        if in_contents:
            continue
        if (line.isupper() or line.lower().startswith("version ")
                or re.fullmatch(r"[-=_*]{3,}", line)
                or re.fullmatch(r"-*\s*Page \d+(?: of \d+)?\s*-*", line, re.I)):
            flush_paragraph()
            continue
        pending.append(line)
    flush_paragraph()
    return paragraphs, sentences


# NEW: Overview requests need context; specific questions need short answers.
def is_overview_query(query):
    return bool(re.match(
        r"^(tell me about|describe|give me (?:an? )?(?:overview|summary) of|"
        r"what can you tell me about)\b",
        query.strip(), flags=re.IGNORECASE
    ))


def answer_question(query, paragraph_index, paragraphs,
                    sentence_index, sentences, embed_query,
                    threshold=0.3, debug=False):
    """Retrieve one concise, source-grounded answer without generating facts."""

    # Earlier answer-selection implementation retained for reference.
    # overview = is_overview_query(query)
    # 
    # # A generic company/business overview is easier to match when its
    # # subject is explicit. This changes the search query, not the answer.
    # search_query = query
    # if overview and re.fullmatch(
    # r"(tell me about|describe)\s+(the|this|our)\s+(company|business|organization|organisation)[.!?]*",
    # query.strip(), flags=re.IGNORECASE
    # ):
    # search_query = "Company business overview: organization history, products and services, employees and offices."
    # 
    # # Convert the question into an embedding.
    # query_embedding = embed_query(search_query)
    # 
    # # Search the FAISS index.
    # # Set debug=True whenever debugging is required.
    # if overview:
    # results = search_index(
    # paragraph_index, query_embedding, paragraphs,
    # k=1, threshold=threshold, debug=debug
    # )
    # else:
    # results = search_index(
    # sentence_index, query_embedding, sentences,
    # k=1, threshold=threshold, debug=debug
    # )
    # 
    # if not results:
    # return None
    # 
    # # Print at most three sentences for an overview, or one for details.
    # # No raw chunks, metadata or similarity scores are shown to the user.
    # return " ".join(split_sentences(results[0]["text"])[:3 if overview else 1])

    # Normalize the question without modifying the source document.
    normalized = re.sub(r"[^\w\s]", " ", query.casefold())
    normalized = " ".join(normalized.split())
    overview = is_overview_query(query)

    # Recognize broad requests for the organization itself, not requests
    # about particular policies. Select the introductory section's first
    # paragraph. The answer is still read from the handbook, never hardcoded.
    company_overview = re.fullmatch(
        r"(?:tell me about|describe|give me (?:an? )?(?:overview|summary) of|"
        r"what can you tell me about|what is)\s+(?:(?:the|this|our)\s+)?"
        r"(?:company|business|organization|organisation)", normalized
    )
    working_hours = re.fullmatch(
        r"(?:what (?:are|is) (?:the |our )?|tell me about (?:the |our )?|"
        r"describe (?:the |our )?)?(?:standard )?(?:working hours|work hours|"
        r"core hours|working week|work schedule)", normalized
    )
    if company_overview or working_hours:
        # Match headings, not company names or factual answer text.
        pattern = r"^(welcome|about|company overview|introduction)\b" if company_overview else r"\bworking hours\b"
        for paragraph in paragraphs:
            if re.search(pattern, paragraph.get("section", ""), re.I):
                # Keep the entire relevant paragraph, including core hours.
                # No unrelated paragraphs or similarity scores are printed.
                return paragraph["text"]

    # For other questions, retain semantic FAISS retrieval using the
    # separate paragraph/sentence indexes as before.
    query_embedding = embed_query(query)
    results = search_index(
        paragraph_index if overview else sentence_index,
        query_embedding, paragraphs if overview else sentences,
        k=3, threshold=threshold, debug=debug
    )
    if not results:
        return None
    return results[0]["text"]


if __name__ == "__main__":

    from src.embeddings import generate_embeddings, embed_query

    DEBUG = False
    THRESHOLD = 0.3

    # Locate the actual employee handbook.
    file_path = Path(__file__).resolve().parents[1] / "data/samples/sample_handbook.txt"

    # Read the document.
    text = file_path.read_text(encoding="utf-8")

    # Clean and split the document into chunks.
    paragraphs, sentences = prepare_answer_chunks(text, file_path.name)

    if not paragraphs or not sentences:
        print("No documents are available to search.")
        raise SystemExit(1)

    # Generate embeddings.
    # Build the FAISS index.
    # Both indexes are built ONCE, outside the question loop.
    # Keep index-building technical output optional.
    if DEBUG:
        print("Starting vector_store.py...", flush=True)
        print("Embedding module imported successfully.")
        print(f"Reading document: {file_path}")
        print("Document loaded successfully.")
        print(f"Created {len(paragraphs)} paragraphs and {len(sentences)} sentences.")
        print("Generating embeddings...")

    paragraph_vectors = generate_embeddings(paragraphs)
    sentence_vectors = generate_embeddings(sentences)

    # Build and populate the FAISS indexes without startup diagnostics
    # unless debug mode is enabled.
    if DEBUG:
        print(f"Embedding shape: {paragraph_vectors.shape}")
        print("Building FAISS index...")

    paragraph_index = build_index(paragraph_vectors, verbose=DEBUG)
    sentence_index = build_index(sentence_vectors, verbose=DEBUG)

    print("Document ready. Enter a question or type 'exit' to quit.")

    # Ask the user a question.
    while True:
        try:
            query = input("\nEnter a question or type 'exit' to quit: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if query.casefold() == "exit":
            print("Goodbye!")
            break

        if not query:
            print("Please enter a valid question.")
            continue

        # Convert the question into an embedding.
        if DEBUG:
            print("Generating query embedding...")
            print("Searching FAISS index...")

        # Search the FAISS index.
        # Set debug=True whenever debugging is required.
        answer = answer_question(
            query, paragraph_index, paragraphs, sentence_index, sentences,
            embed_query, threshold=THRESHOLD, debug=DEBUG
        )

        # Display the results.
        if not answer:
            print("Information not available.")
        else:
            print(f"\n{answer}")


# -------------------------------------------------------------------------
# CHANGE LOG - Final cleanup of the command-line search program
# -------------------------------------------------------------------------
# 1. Kept all original comments, legacy examples and the search_index()
#    debugging option for later reference.
# 2. Preserved results.append(result) and return results to avoid the
#    earlier regression where search_index() always returned None.
# 3. Kept the FAISS search function and its metadata contract unchanged,
#    so it remains available for Streamlit integration.
# 4. Prepared separate paragraph-level and sentence-level indexes to
#    prevent table-of-contents text and unrelated chunks being displayed.
# 5. Used paragraph retrieval for overview questions (up to three
#    sentences) and sentence retrieval for specific questions (one).
# 6. Added generic company/business overview query wording to improve
#    retrieval without hardcoding the name or facts of the company.
# 7. Kept the provisional threshold of 0.3. It is not a guarantee of
#    relevance and should be calibrated using positive and negative tests.
# 8. Added a while loop so users can ask multiple questions without
#    reloading the model or rebuilding the indexes.
# 9. Added case-insensitive 'exit', blank-input handling, and graceful
#    EOF/Ctrl+C handling.
# 10. Disabled debug output by default; normal output is only the answer
#     or a clear message if no result passes the threshold.
# 11. Resolved the handbook path relative to the current Python file.
# 12. No generated or hardcoded answer: all returned sentences come from
#     the actual source document. No additional third-party library needed.
# -------------------------------------------------------------------------

# -------------------------------------------------------------------------
# FOLLOW-UP FIX - Preserve document structure and explicitly route overview questions.
# 1. Preserve numbered headings as section metadata and skip the table of contents.
# 2. Match company/business overview and working-hours queries to their sections.
# 3. Return the introductory paragraph from the selected section, not a hardcoded answer.
# 4. Keep FAISS retrieval for all other questions, the existing loop and debug settings.
# 5. Previous implementation and comments remain above for reference.
# -------------------------------------------------------------------------