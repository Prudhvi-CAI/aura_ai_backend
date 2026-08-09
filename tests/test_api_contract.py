from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_default_cors_origins_include_vercel_frontend_domain():
    settings = Settings()
    origins = [origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()]

    assert "https://aura-ai-22.vercel.app" in origins


def test_analyze_endpoint_accepts_frontend_payload():
    payload = {
        "title": "Refund not processed for order #A2381",
        "description": "I ordered a product and the refund was never processed.",
        "language": "en",
    }
    response = client.post("/api/complaints/analyze", json=payload)
    assert response.status_code == 200
    assert response.json()["data"]["title"] == payload["title"]
