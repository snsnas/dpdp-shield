from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
HEADERS = {"Authorization": "Bearer dev-key-change-me"}

def test_scan_requires_auth():
    assert client.post("/v1/scan", json={"text": "hello"}).status_code == 401

def test_scan_redacts_email():
    response = client.post("/v1/scan", headers=HEADERS, json={"text": "email me at test@example.com"})
    assert response.status_code == 200
    assert "test@example.com" not in response.json()["sanitized_text"]

def test_metrics_endpoint():
    response = client.get("/v1/admin/metrics", headers=HEADERS)
    assert response.status_code == 200
    assert "requests_scanned" in response.json()
