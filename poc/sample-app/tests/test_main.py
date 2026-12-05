from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoints():
    assert client.get("/healthz").json() == {"status": "ok"}
    assert client.get("/readyz").json() == {"status": "ready"}


def test_index_reports_service():
    body = client.get("/").json()
    assert body["service"] == "sample-api"
    assert "version" in body
