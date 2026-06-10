import re
import numpy as np
import google.generativeai as genai
from app.config import GEMINI_API_KEY
import time

genai.configure(api_key=GEMINI_API_KEY)


# ─── Utility ────────────────────────────────────────────────

def split_into_sentences(text: str) -> list[str]:
    sentences = re.split(r'(?<=[.?!])\s+', text)
    return [s.strip() for s in sentences if s.strip()]


def cosine_similarity(a: list, b: list) -> float:
    a = np.array(a)
    b = np.array(b)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

def embed_sentences(sentences: list[str]) -> list[list[float]]:
    embeddings = []
    for i, sentence in enumerate(sentences):
        try:
            result = genai.embed_content(
                model="models/gemini-embedding-001",
                content=sentence
            )
            embeddings.append(result["embedding"])
            time.sleep(0.7)  # stay under 100 requests per minute
        except Exception as e:
            print(f"Retrying sentence {i} after rate limit...")
            time.sleep(35)  # wait and retry once
            result = genai.embed_content(
                model="models/gemini-embedding-001",
                content=sentence
            )
            embeddings.append(result["embedding"])
    return embeddings

# ─── Semantic Chunker ────────────────────────────────────────

def semantic_chunk(text: str, threshold: float = 0.6) -> list[str]:
    sentences = split_into_sentences(text)

    if len(sentences) == 0:
        return []
    if len(sentences) == 1:
        return sentences

    print(f"Embedding {len(sentences)} sentences for semantic chunking...")
    embeddings = embed_sentences(sentences)

    chunks = []
    current_chunk = [sentences[0]]

    for i in range(1, len(sentences)):
        similarity = cosine_similarity(embeddings[i - 1], embeddings[i])

        if similarity >= threshold:
            # same topic, keep in current chunk
            current_chunk.append(sentences[i])
        else:
            # topic changed, start new chunk
            chunks.append(" ".join(current_chunk))
            current_chunk = [sentences[i]]

    # dont forget the last chunk
    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks



def recursive_chunk(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end].strip())
        start += chunk_size - overlap
    return [c for c in chunks if c]




def chunk_text(text: str, method: str = "semantic") -> list[str]:
    if method == "semantic":
        return semantic_chunk(text)
    elif method == "recursive":
        return recursive_chunk(text)
    else:
        raise ValueError(f"Unknown chunking method: {method}")


if __name__ == "__main__":
    sample = """
    Artificial intelligence is transforming the world. 
    Machine learning models can now understand language better than ever.
    The stock market closed higher today. Investors were pleased with earnings.
    Neural networks are inspired by the human brain. They learn from data.
    The weather tomorrow will be sunny with a high of 25 degrees.
    """

    print("=== SEMANTIC CHUNKS ===")
    chunks = chunk_text(sample, method="semantic")
    for i, chunk in enumerate(chunks):
        print(f"Chunk {i+1}: {chunk}")
        print()

    print("=== RECURSIVE CHUNKS ===")
    chunks = chunk_text(sample, method="recursive")
    for i, chunk in enumerate(chunks):
        print(f"Chunk {i+1}: {chunk}")
        print()