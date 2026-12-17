from fastapi.testclient import TestClient

from adapters.llm import ModelDecision, ModelMessage
from agent.shopping_agent import ShoppingAgent
from app.main import create_app
from bootstrap import build_tool_registry
from models.actions import PendingAction
from models.conversation import ChatRequest


class FakeLLM:
    def decide(self, messages: list[ModelMessage], tools: list[dict]) -> ModelDecision:
        if any(message.role == "tool" for message in messages):
            return ModelDecision(content="Đã tìm thấy sản phẩm.")
        return ModelDecision(
            tool_name="search_products",
            tool_arguments={"query": "kem dưỡng"},
        )


def test_chat_uses_injected_agent_loop() -> None:
    agent = ShoppingAgent(build_tool_registry(demo=True), llm=FakeLLM())
    response = agent.respond(
        ChatRequest(
            conversation_id="c1",
            message="Tìm kem dưỡng",
            page_product_id="p-10",
        )
    )
    assert response.message == "Đã tìm thấy sản phẩm."
    assert len(response.products) == 1
    assert response.tool_calls[0].name == "search_products"


def test_sync_endpoint_returns_zero_in_demo_mode() -> None:
    client = TestClient(create_app(demo=True))
    res = client.post("/api/ai/sync")
    assert res.status_code == 200
    assert res.json() == {"synced_documents": 0, "mode": "demo"}


def test_registry_prepare_add_to_cart_returns_pending_action() -> None:
    registry = build_tool_registry(demo=True)
    result = registry.invoke(
        "prepare_add_to_cart",
        {"variant_id": "v1", "product_name": "Kem chống nắng", "quantity": 2},
    )
    assert isinstance(result, PendingAction)
    assert result.confirmation_required is True
    assert result.action.quantity == 2


def test_feedback_endpoint_records_feedback() -> None:
    client = TestClient(create_app(demo=True))
    res = client.post(
        "/api/ai/feedback",
        json={"conversation_id": "feedback-test", "rating": 1, "comment": "Hữu ích"},
    )
    assert res.status_code == 204


def test_customer_context_requires_consent_to_store() -> None:
    client = TestClient(create_app(demo=True))
    res = client.post(
        "/api/ai/context",
        json={
            "conversation_id": "context-test",
            "consent": True,
            "skin_type": "oily",
            "concerns": ["acne"],
            "budget_max_vnd": 500000,
        },
    )
    assert res.status_code == 200
    assert res.json()["stored"] is True

    denied = client.post(
        "/api/ai/context",
        json={"conversation_id": "context-denied", "consent": False},
    )
    assert denied.status_code == 200
    assert denied.json()["stored"] is False

