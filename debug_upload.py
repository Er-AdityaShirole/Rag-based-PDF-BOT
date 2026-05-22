from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
file_path = Path("test_upload.txt")
file_path.write_text("Hello world.\nThis is a test file for upload.")
with file_path.open("rb") as f:
    response = client.post("/upload", files={"files": ("test_upload.txt", f, "text/plain")})
print(response.status_code)
print(response.text)
