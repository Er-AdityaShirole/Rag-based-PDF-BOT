## Quick Start

### Step 1: Environment Setup

```bash
# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1  # On Windows

# Install dependencies (this is running now)
pip install -r requirements.txt
```

### Step 2: Configuration

Copy `.env.example` to `.env`:

```bash
copy .env.example .env
```

Edit `.env` with your settings:
- `LLM_PROVIDER`: Set to `huggingface` or `openai`
- `HUGGINGFACE_API_TOKEN`: Leave blank to use local model
- `OPENAI_API_KEY`: Only if using OpenAI

### Step 3: Start the API

**Locally (development):**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: http://localhost:8000

Interactive documentation: http://localhost:8000/docs

**With Docker:**
```bash
docker compose up --build
```

---

## API Usage Examples

### 1. Health Check

```bash
curl http://localhost:8000/health
```

Response:
```json
{"status": "ok"}
```

### 2. Upload Documents

```bash
curl -X POST "http://localhost:8000/upload" \
  -F "files=@document1.pdf" \
  -F "files=@document2.txt"
```

Response:
```json
[
  {
    "id": 1,
    "filename": "document1.pdf",
    "upload_date": "2026-05-16T10:00:00",
    "num_pages": 15,
    "chunk_count": 45,
    "source": "./uploads/uuid_document1.pdf"
  }
]
```

### 3. List Documents

```bash
curl http://localhost:8000/documents
```

Response:
```json
[
  {
    "id": 1,
    "filename": "document1.pdf",
    ...
  }
]
```

### 4. Get Document Details

```bash
curl http://localhost:8000/documents/1
```

### 5. Query Documents

```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the main topic of the document?"}'
```

Response:
```json
{
  "answer": "The document discusses...",
  "sources": [
    {
      "document_id": "1",
      "chunk_index": 5,
      "snippet": "The main topic is..."
    }
  ]
}
```

---

## Running Tests

Once dependencies are installed:

```bash
# Activate venv first
.\venv\Scripts\Activate.ps1

# Run pytest
python -m pytest -v
```

---

## Project Structure Explained

```
rag pdf bot/
├── app/
│   ├── main.py          # FastAPI app and route handlers
│   ├── processing.py    # Document extraction, chunking, embeddings, retrieval
│   ├── llm.py          # LLM provider integration
│   ├── db.py           # SQLite database setup
│   ├── models.py       # SQLModel (Document metadata)
│   ├── schemas.py      # Pydantic request/response models
│   └── config.py       # Settings and configuration
├── tests/
│   ├── test_main.py        # API endpoint tests
│   └── test_processing.py  # Chunking and retrieval tests
├── Dockerfile           # Container definition
├── docker-compose.yml   # Multi-service orchestration
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

---

## How The RAG Pipeline Works

1. **Document Upload** → User uploads PDF/TXT/DOCX
2. **Text Extraction** → Extract text from document
3. **Chunking** → Split text into overlapping chunks (1000 tokens each)
4. **Embeddings** → Convert chunks to vectors using SentenceTransformers
5. **Storage** → Store in Chroma vector database + metadata in SQLite
6. **Query** → User asks a question
7. **Retrieval** → Find top 3 relevant chunks using similarity search
8. **LLM** → Pass chunks + query to LLM for answer generation
9. **Response** → Return answer + source references

---

## Troubleshooting

### Issue: "No module named fastapi"
**Solution:** Make sure you activated the venv and ran `pip install -r requirements.txt`

```bash
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Issue: ChromaDB persists data but I want to reset
**Solution:** Delete the `chromadb/` folder and `app.db` file

```bash
rm -r chromadb/
rm app.db
```

Then restart the app.

### Issue: No LLM token configured
**Solution:** The app will automatically fall back to a local model (`google/flan-t5-small`)

This uses less memory but is slower. For production, use Hugging Face or OpenAI.

---

## Deployment Notes

### Docker
The project is Dockerized and ready for deployment:
- All dependencies bundled
- Volumes for uploads, embeddings, and database
- Environment variables for configuration

### Cloud Deployment
- **AWS**: Push image to ECR, deploy on ECS/Fargate
- **GCP**: Push to Cloud Run or Container Registry
- **Azure**: Push to Container Registry, deploy on App Service

---

## Next Steps

1. ✅ Core API is ready
2. ✅ Document processing pipeline is ready
3. ✅ LLM integration is ready
4. 🔄 Install dependencies (in progress)
5. ⏳ Test the API
6. ⏳ Add frontend (optional)
7. ⏳ Deploy to cloud

