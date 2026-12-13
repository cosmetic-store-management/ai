from fastapi.testclient import TestClient

from app.main import create_app

app = create_app(demo=True)


def test_health() -> None:
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "ai"}


def test_chat_returns_catalog_cards() -> None:
    response = TestClient(app).post(
        "/api/ai/chat",
        json={"conversation_id": "conversation-1", "message": "kem dưỡng"},
    )
    assert response.status_code == 200
    assert response.json()["products"][0]["product_id"] == "demo-product-001"

