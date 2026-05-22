import traceback
from fastapi.testclient import TestClient
from app.main import app
from pathlib import Path
import tempfile

client = TestClient(app)
try:
    with tempfile.NamedTemporaryFile(suffix='.txt', delete=False, mode='w', encoding='utf-8') as tf:
        tf.write('Hello from test upload. This is a simple file for the RAG PDF bot.')
        temp_path = Path(tf.name)
    with temp_path.open('rb') as f:
        response = client.post('/upload', files={'files': (temp_path.name, f, 'text/plain')})
    print('status_code', response.status_code)
    print('response headers', response.headers)
    try:
        print('response json', response.json())
    except Exception:
        print('response text', response.text)
except Exception:
    traceback.print_exc()
