from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_capabilities_do_not_expose_secrets():
    response = client.get("/v1/capabilities")
    assert response.status_code == 200
    assert "ai_api_key" not in response.json()


def test_reel_duration_is_validated():
    response = client.post("/v1/video/reels", json={"prompt": "A short story", "duration_seconds": 120})
    assert response.status_code == 422
