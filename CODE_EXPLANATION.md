# RAG PDF Bot: Code Explanation

This document explains what happens in each file and how the system works end-to-end.

---

## System Flow

```
User Upload → Extract Text → Chunk Text → Embed → Store (Chroma + SQLite)
                                                            ↓
                                                      User Query
                                                            ↓
                                                    Retrieve Chunks
                                                            ↓
                                                      Pass to LLM
                                                            ↓
                                                    Return Answer
```

---

## File-by-File Explanation

### `app/config.py`
**What:** Central configuration management

**Key parts:**
- `LLM_PROVIDER`: Which LLM to use (openai, huggingface, or local)
- `CHUNK_SIZE`: How big each text chunk is (1000 tokens)
- `CHUNK_OVERLAP`: How much chunks overlap (200 tokens)
- `TOP_K`: How many relevant chunks to retrieve for each query (3)

**Why this matters:** All settings are in one place. Easy to change without editing code.

---

### `app/db.py`
**What:** SQLite database setup

**Key parts:**
- `engine`: SQLite connection
- `init_db()`: Creates tables for the first time
- `get_session()`: Provides database connection to API routes

**What it does:**
1. Creates a SQLite file at path specified in `DATABASE_URL`
2. When a document is uploaded, metadata is saved here
3. API routes use `get_session()` as a dependency to access the database

**Why SQLite:** Simple, no setup needed, perfect for small projects and evaluations.

---

### `app/models.py`
**What:** Database schema using SQLModel

**The `Document` table:**
```
id (primary key)
filename (string)
upload_date (timestamp)
num_pages (integer)
chunk_count (integer)
source (path to uploaded file)
```

**Why this matters:** When a PDF is uploaded, this info is stored. Later, you can list all uploaded documents.

---

### `app/schemas.py`
**What:** Data validation for API requests and responses

**Key schemas:**
- `QueryRequest`: What the user sends when asking a question
  - `query`: string (e.g., "What is AI?")

- `QueryResponse`: What the API returns
  - `answer`: The LLM's answer
  - `sources`: List of document chunks that were used

- `DocumentRead`: Metadata about an uploaded document

**Why this matters:** Ensures API requests are valid before processing. Prevents crashes from bad input.

---

### `app/processing.py`
**The heart of the RAG system**

#### Text Extraction
```python
extract_pdf_text()      # Uses PyPDF2 to get text from PDFs
extract_text_file()     # Reads .txt files
extract_docx_text()     # Uses python-docx for Word files
```

#### Chunking
```python
chunk_text(text)
```
Splits text into overlapping chunks:
- Default: 1000 tokens per chunk
- Overlap: 200 tokens between chunks
- Why: LLMs have token limits. Also, overlapping helps with retrieval accuracy.

#### Embeddings & Storage
```python
embed_texts(texts)               # Convert text to vectors using SentenceTransformers
add_chunks_to_store()            # Save embeddings to ChromaDB
get_collection()                 # Get/create the Chroma collection
```

#### Retrieval
```python
retrieve_similar_chunks(query)   # Find top-k chunks similar to query
```
Uses vector similarity search in Chroma to find relevant chunks.

**The flow:**
1. User uploads `document.pdf`
2. Extract text from PDF
3. Chunk into smaller pieces
4. Convert each chunk to a 384-dimensional vector (using all-MiniLM-L6-v2 model)
5. Store vectors + metadata in Chroma
6. Store filename + page count in SQLite

---

### `app/llm.py`
**What:** Different LLM options

**Three providers:**

1. **OpenAI** (`openai_answer()`)
   - Uses GPT-3.5-turbo
   - Requires API key
   - Best quality, costs money

2. **Hugging Face** (`huggingface_inference()`)
   - Free tier available
   - Uses google/flan-t5-small
   - Good for prototyping

3. **Local** (`local_flan_answer()`)
   - No API key needed
   - Runs locally
   - Uses google/flan-t5-small
   - Slowest but fully free

**The `generate_answer()` function:**
1. Takes query + retrieved chunks
2. Builds a prompt with context
3. Calls the selected LLM
4. Returns the answer

**Prompt template:**
```
"Use the following document excerpts to answer the question. 
If the answer is not in the context, say it's not available.

Source 1: [chunk text]
Source 2: [chunk text]
...

Question: [user query]
Answer:"
```

---

### `app/main.py`
**What:** FastAPI REST API

**Endpoints:**

#### `POST /upload`
- User sends files
- Server processes each file:
  1. Save to disk
  2. Extract text
  3. Chunk and embed
  4. Store in Chroma
  5. Save metadata in SQLite
- Returns metadata of uploaded documents

#### `GET /documents`
- Returns list of all uploaded documents
- Shows: filename, pages, chunks, upload date

#### `GET /documents/{id}`
- Returns details of one document

#### `POST /query`
- User sends a question
- Server:
  1. Converts query to embedding
  2. Searches Chroma for similar chunks
  3. Passes chunks + query to LLM
  4. Returns answer + source references

#### `GET /health`
- Simple health check
- Used by deployment systems to check if app is running

**Why FastAPI:**
- Auto-generates API docs at `/docs`
- Type hints for safety
- Fast and modern

---

## Data Flow: Upload Example

```
1. User uploads "report.pdf" via POST /upload
   ↓
2. save_upload_file() saves it to ./uploads/uuid_report.pdf
   ↓
3. extract_pdf_text() reads PDF, returns text + page count
   ↓
4. chunk_text() splits text into ~50 chunks
   ↓
5. embed_texts() converts chunks to 384-dim vectors
   ↓
6. Vectors stored in ChromaDB with metadata:
   - document_id: 1
   - chunk_index: 0-49
   - filename: report.pdf
   - snippet: first 200 chars
   ↓
7. Document metadata stored in SQLite:
   - id: 1
   - filename: report.pdf
   - num_pages: 25
   - chunk_count: 50
   ↓
8. API returns DocumentRead object to user
```

---

## Data Flow: Query Example

```
1. User asks: "What is the conclusion?"
   POST /query with {"query": "What is the conclusion?"}
   ↓
2. retrieve_similar_chunks() finds top 3 chunks:
   - Chunk 45 from document 1: "In conclusion..."
   - Chunk 30 from document 2: "The final thoughts..."
   - Chunk 20 from document 1: "Conclusion section discusses..."
   ↓
3. build_prompt() creates:
   "Use the following document excerpts...
   Source 1: In conclusion...
   Source 2: The final thoughts...
   Source 3: Conclusion section discusses...
   Question: What is the conclusion?
   Answer:"
   ↓
4. generate_answer() calls LLM with prompt
   ↓
5. LLM returns: "The documents conclude that..."
   ↓
6. API returns:
   {
     "answer": "The documents conclude that...",
     "sources": [
       {"document_id": "1", "chunk_index": 45, "snippet": "In conclusion..."},
       {"document_id": "2", "chunk_index": 30, "snippet": "The final thoughts..."},
       {"document_id": "1", "chunk_index": 20, "snippet": "Conclusion section..."}
     ]
   }
```

---

## Tests (`tests/` folder)

### `test_processing.py`
Tests the document processing pipeline:
- `test_chunk_text_splits_into_chunks()`: Verify text is chunked correctly
- `test_chunk_text_preserves_text_order()`: Verify chunk order is maintained

### `test_main.py`
Tests the API:
- `test_health_endpoint()`: Verify `/health` works
- `test_documents_endpoint_returns_list()`: Verify `/documents` returns a list

---

## Key Technologies Explained

### ChromaDB (Vector Database)
- Stores embeddings (vectors)
- Allows similarity search
- No setup needed, embeds in app

### SentenceTransformers
- Converts text to vectors
- Model: `all-MiniLM-L6-v2` (384 dimensions)
- Fast and accurate

### SQLModel
- Combines SQLAlchemy + Pydantic
- Type-safe database models

### FastAPI
- Modern REST framework
- Auto-generates OpenAPI docs
- Excellent error handling

---

## Architecture Diagram

```
┌─────────────────────────────────────┐
│   User (Postman / Browser / CLI)    │
└──────────────┬──────────────────────┘
               │
        ┌──────▼──────┐
        │   FastAPI   │
        │   (main.py) │
        └──────┬──────┘
               │
        ┌──────┴──────────────────────┐
        │                             │
   ┌────▼────┐                   ┌───▼────┐
   │ Upload  │                   │ Query  │
   │ Handler │                   │Handler │
   └────┬────┘                   └───┬────┘
        │                            │
   ┌────▼──────────────┐         ┌───▼──────────────┐
   │ processing.py     │         │ processing.py    │
   │ - Extract text    │         │ - Retrieve chunks│
   │ - Chunk text      │         │ llm.py           │
   │ - Embed chunks    │         │ - Call LLM       │
   │ - Store in Chroma │         │ - Format answer  │
   └────┬──────────────┘         └───┬──────────────┘
        │                            │
   ┌────▼────────────────────────────▼──────┐
   │     Storage Layer                       │
   ├──────────────┬──────────────────────────┤
   │  SQLite      │    ChromaDB              │
   │  (metadata)  │    (embeddings)          │
   └──────────────┴──────────────────────────┘
```

---

## Evaluation Checklist

When asked "What did you do?", explain:

- ✅ Built REST API with FastAPI
- ✅ Implemented document upload with PDF/TXT/DOCX support
- ✅ Chunked documents for efficient retrieval
- ✅ Used SentenceTransformers for embeddings
- ✅ Integrated ChromaDB for vector storage
- ✅ Used SQLite for metadata
- ✅ Implemented retrieval (similarity search)
- ✅ Integrated free LLM options (Hugging Face + local)
- ✅ Created Dockerized setup
- ✅ Wrote tests for core functionality
- ✅ Generated OpenAPI documentation

---

## How to Explain Each Component

### If asked about the upload flow:
"When a user uploads a PDF, the system extracts all text using PyPDF2. It then splits the text into chunks of 1000 tokens with 200-token overlap to maintain context. Each chunk is converted to a vector using the SentenceTransformers model, which creates a 384-dimensional embedding. These embeddings are stored in ChromaDB for similarity search, and the document metadata is stored in SQLite for tracking."

### If asked about the query flow:
"When a user asks a question, the system converts their query into an embedding using the same SentenceTransformers model. It then searches ChromaDB for the top 3 most similar chunks using vector similarity. These chunks are passed to the configured LLM (Hugging Face or local) along with the original question. The LLM generates an answer using the retrieved context, and the system returns both the answer and the source chunks that were used."

### If asked why ChromaDB:
"ChromaDB is a lightweight vector database that doesn't require external infrastructure. It persists data to disk and is perfect for development and evaluation scenarios. For production, it could be swapped for Pinecone or Weaviate without changing the API."

### If asked about the free LLM:
"By default, the system uses Hugging Face's free inference API with google/flan-t5-small. If no API token is provided, it falls back to a local version of the same model, which means zero costs but slightly slower inference. The system is architected to support swapping LLM providers easily."

