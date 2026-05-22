#!/bin/bash
# Quick startup script for testing the RAG app

echo "Starting RAG PDF Bot..."
echo "Initializing database..."
python -c "from app.db import init_db; init_db(); print('✓ Database initialized')"

echo ""
echo "Starting API server..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
