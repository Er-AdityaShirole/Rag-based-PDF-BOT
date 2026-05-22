from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint() -> None:
    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_documents_endpoint_returns_list() -> None:
    client = TestClient(app)
    response = client.get("/documents")

    assert response.status_code == 200
    assert isinstance(response.json(), list)
