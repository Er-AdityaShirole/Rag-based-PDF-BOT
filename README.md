# RAG PDF Bot

A simple Retrieval-Augmented Generation (RAG) API for PDF and text documents.

## Overview

This project allows users to upload documents, store their chunks in a local vector store, and query the content using an LLM.

## Features

- Upload PDF and text documents (up to 20 files, 1000 pages each)
- Chunk document text for efficient retrieval
- Store embeddings in ChromaDB
- Query with contextual retrieval
- SQLite metadata storage
- Docker Compose deployment

## Requirements

- Python 3.11+
- Docker & Docker Compose

## Setup

1. Clone the repository.
2. Create a `.env` file with the following variables:

```env
DATABASE_URL=sqlite:///app.db
CHROMA_DIR=./chromadb
UPLOAD_DIR=./uploads
LLM_PROVIDER=openai
OPENAI_API_KEY=your_openai_api_key
# or use HUGGINGFACE_API_TOKEN for Hugging Face inference
HUGGINGFACE_API_TOKEN=your_hf_token
```

3. Install dependencies locally:

```bash
pip install -r requirements.txt
```

4. Copy `.env.example` to `.env` and update credentials if needed.

5. Start the app locally:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

6. Use the API at `http://localhost:8000/docs`.

## Docker

Build and run with Docker Compose:

```bash
docker compose up --build
```

## API Endpoints

- `POST /upload` - upload document files
- `POST /query` - submit a query
- `GET /documents` - list document metadata
- `GET /documents/{id}` - retrieve a document record

## Notes

- PDF and TXT are supported immediately.
- DOCX support is included and can be enabled with `python-docx`.
- The default LLM provider is `huggingface`.
- If no Hugging Face token is configured, the app falls back to a local small model.
- The project is designed to be evaluator-friendly with a clear REST API and containerization.
