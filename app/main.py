import os

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse
from sqlmodel import Session, select

from app.config import Settings
from app.db import get_session, init_db
from app.llm import generate_answer
from app.models import Document
from app.processing import (
    add_chunks_to_store,
    chunk_text,
    ensure_upload_dir,
    extract_file_text,
    retrieve_similar_chunks,
    save_upload_file,
)
from app.schemas import DocumentRead, QueryRequest, QueryResponse, SourceItem

settings = Settings()
app = FastAPI(title="RAG PDF Bot")


@app.on_event("startup")
def startup_event() -> None:
    init_db()
    ensure_upload_dir()


def process_upload_file(upload_file: UploadFile, session: Session) -> DocumentRead:
    filepath = save_upload_file(upload_file)

    try:
        text, num_pages = extract_file_text(filepath)

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    chunks = chunk_text(text)

    if not chunks:
        raise HTTPException(
            status_code=400,
            detail=f"Uploaded file {upload_file.filename} contains no text."
        )

    document = Document(
        filename=upload_file.filename,
        num_pages=num_pages,
        chunk_count=len(chunks),
        source=str(filepath),
    )

    session.add(document)
    session.commit()
    session.refresh(document)

    add_chunks_to_store(document, chunks)

    return DocumentRead(
        id=document.id,
        filename=document.filename,
        upload_date=document.upload_date,
        num_pages=document.num_pages,
        chunk_count=document.chunk_count,
        source=document.source,
    )

from typing import Annotated

@app.post("/upload", response_model=list[DocumentRead])
async def upload_documents(
    files: Annotated[list[UploadFile], File(description="Multiple files")],
    session: Session = Depends(get_session)
) -> list[DocumentRead]:

    if len(files) > settings.MAX_DOCS:
        raise HTTPException(
            status_code=400,
            detail="Cannot upload more than 20 documents at once."
        )

    stored_documents: list[DocumentRead] = []

    for upload_file in files:
        stored_documents.append(process_upload_file(upload_file, session))

    return stored_documents


@app.post("/upload-file", response_model=DocumentRead)
async def upload_single_document(
    file: UploadFile = File(...),
    session: Session = Depends(get_session)
) -> DocumentRead:

    return process_upload_file(file, session)


@app.get("/documents", response_model=list[DocumentRead])
def list_documents(
    session: Session = Depends(get_session)
) -> list[DocumentRead]:

    statement = select(Document)
    results = session.exec(statement).all()

    return results


@app.get("/documents/{document_id}", response_model=DocumentRead)
def get_document(
    document_id: int,
    session: Session = Depends(get_session)
) -> DocumentRead:

    document = session.get(Document, document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return document


@app.post("/query", response_model=QueryResponse)
def query_documents(request: QueryRequest) -> QueryResponse:

    hits = retrieve_similar_chunks(
        request.query,
        top_k=settings.TOP_K
    )

    if not hits:
        raise HTTPException(
            status_code=404,
            detail="No relevant document chunks were found."
        )

    chunk_texts = [item["text"] for item in hits]

    answer = generate_answer(
        request.query,
        chunk_texts
    )

    sources = [
        SourceItem(
            document_id=str(hit["metadata"].get("document_id", "")),
            chunk_index=hit["metadata"].get("chunk_index", 0),
            snippet=hit["metadata"].get("snippet", "")[:200],
        )
        for hit in hits
    ]

    return QueryResponse(
        answer=answer,
        sources=sources
    )


@app.get("/health")
def health_check() -> JSONResponse:

    return JSONResponse(
        status_code=200,
        content={"status": "ok"}
    )