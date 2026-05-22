import os
import uuid
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

import chromadb
from chromadb.config import Settings as ChromaSettings
from PyPDF2 import PdfReader
from sentence_transformers import SentenceTransformer
from sqlmodel import select
from starlette.datastructures import UploadFile

from app.config import Settings
from app.models import Document

settings = Settings()

EMBEDDING_MODEL = SentenceTransformer("all-MiniLM-L6-v2")
_chroma_client = None
_chroma_collection = None


def ensure_upload_dir() -> None:
    Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)


def get_chroma_client():
    global _chroma_client
    if _chroma_client is None:
        client_settings = ChromaSettings()
        _chroma_client = chromadb.PersistentClient(
            path=settings.CHROMA_DIR,
            settings=client_settings,
        )
    return _chroma_client


def get_collection():
    global _chroma_collection
    if _chroma_collection is None:
        client = get_chroma_client()
        _chroma_collection = client.get_or_create_collection(name="documents")
    return _chroma_collection


def save_upload_file(upload_file: UploadFile) -> Path:
    ensure_upload_dir()
    filename = f"{uuid.uuid4().hex}_{upload_file.filename}"
    filepath = Path(settings.UPLOAD_DIR) / filename
    with filepath.open("wb") as buffer:
        buffer.write(upload_file.file.read())
    return filepath


def extract_pdf_text(filepath: Path) -> Tuple[str, int]:
    reader = PdfReader(filepath)
    page_count = len(reader.pages)
    if page_count > settings.MAX_PDF_PAGES:
        raise ValueError(f"PDF exceeds maximum allowed pages ({settings.MAX_PDF_PAGES}).")

    text_parts: List[str] = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        text_parts.append(page_text)

    return "\n\n".join(text_parts), page_count


def extract_docx_text(filepath: Path) -> Tuple[str, int]:
    from docx import Document as DocxDocument

    doc = DocxDocument(filepath)
    paragraphs = [paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip()]
    return "\n\n".join(paragraphs), len(doc.paragraphs)


def extract_text_file(filepath: Path) -> Tuple[str, int]:
    with filepath.open("r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    return content, content.count("\n") + 1


def extract_file_text(filepath: Path) -> Tuple[str, int]:
    suffix = filepath.suffix.lower()
    if suffix == ".pdf":
        return extract_pdf_text(filepath)
    if suffix == ".txt":
        return extract_text_file(filepath)
    if suffix == ".docx":
        return extract_docx_text(filepath)
    raise ValueError("Unsupported file type. Only PDF, TXT, and DOCX are supported.")


def chunk_text(text: str, chunk_size: int = None, overlap: int = None) -> List[str]:
    if chunk_size is None:
        chunk_size = settings.CHUNK_SIZE
    if overlap is None:
        overlap = settings.CHUNK_OVERLAP

    tokens = text.split()
    if not tokens:
        return []

    chunks: List[str] = []
    start = 0
    while start < len(tokens):
        end = min(start + chunk_size, len(tokens))
        chunk = " ".join(tokens[start:end]).strip()
        if chunk:
            chunks.append(chunk)
        if end == len(tokens):
            break
        start = end - overlap
        if start < 0:
            start = 0
    return chunks


def embed_texts(texts: Iterable[str]) -> List[List[float]]:
    embeddings = EMBEDDING_MODEL.encode(list(texts), show_progress_bar=False, convert_to_numpy=True)
    return embeddings.tolist()


def add_chunks_to_store(document: Document, chunks: List[str]) -> None:
    if not chunks:
        raise ValueError("Document contains no text data to index.")

    collection = get_collection()
    ids = [f"{document.id}_{index}" for index in range(len(chunks))]
    metadatas = [
        {
            "document_id": document.id,
            "chunk_index": index,
            "filename": document.filename,
            "snippet": chunk[:200],
        }
        for index, chunk in enumerate(chunks)
    ]
    embeddings = embed_texts(chunks)

    collection.add(
        ids=ids,
        documents=chunks,
        metadatas=metadatas,
        embeddings=embeddings,
    )


def retrieve_similar_chunks(query: str, top_k: int) -> List[Dict]:
    collection = get_collection()
    response = collection.query(
        query_texts=[query],
        n_results=top_k,
        include=["documents", "metadatas"],
    )
    documents = response.get("documents", [[]])[0]
    metadatas = response.get("metadatas", [[]])[0]
    results: List[Dict] = []
    for text, metadata in zip(documents, metadatas):
        results.append(
            {
                "text": text,
                "metadata": metadata,
            }
        )
    return results
