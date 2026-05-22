import requests
from pathlib import Path

base_url = "http://127.0.0.1:8000"
file_path = Path("test_upload.txt")
file_path.write_text("Hello from test upload. This is a simple file for the RAG PDF bot.", encoding="utf-8")
with file_path.open("rb") as f:
    response = requests.post(f"{base_url}/upload", files={"files": (file_path.name, f, "text/plain")})
print("status_code:", response.status_code)
print(response.text)
