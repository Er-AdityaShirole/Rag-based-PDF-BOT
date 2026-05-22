from fastapi.testclient import TestClient
from app.main import app
import json
client = TestClient(app)
openapi = client.get('/openapi.json').json()
comp = openapi['components']['schemas']['Body_upload_documents_upload_post']
print(json.dumps(comp, indent=2))
