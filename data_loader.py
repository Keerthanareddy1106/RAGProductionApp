
import os
import re

from openai import OpenAI
from llama_index.readers.file import PDFReader
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.getenv(
        "OPENAI_BASE_URL",
        "http://localhost:11434/v1"
    ),
    api_key=os.getenv("OPENAI_API_KEY", "ollama"),
)

EMBED_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")
EMBED_DIM = int(os.getenv("EMBEDDING_DIMENSION", "768"))

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


def split_text(text: str) -> list[str]:
    # Split without invoking NLTK
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())

    chunks = []
    current = ""

    for sentence in sentences:
        if not sentence:
            continue

        if len(current) + len(sentence) <= CHUNK_SIZE:
            current = (current + " " + sentence).strip()
        else:
            if current:
                chunks.append(current)

            # Preserve overlap from the previous chunk
            overlap = current[-CHUNK_OVERLAP:] if current else ""
            current = (overlap + " " + sentence).strip()

    if current:
        chunks.append(current)

    return chunks


def load_and_chunk_pdf(path: str):
    docs = PDFReader().load_data(file=path)
    texts = [d.text for d in docs if getattr(d, "text", None)]

    chunks = []

    for text in texts:
        chunks.extend(split_text(text))

    return chunks


def embed_texts(texts: list[str]) -> list[list[float]]:
    response = client.embeddings.create(
        model=EMBED_MODEL,
        input=texts,
    )

    return [item.embedding for item in response.data]
