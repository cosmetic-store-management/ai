"""Run the AI contract locally with a deterministic catalog fixture.

This measures agent/guardrail/tool behavior without Docker, a live backend, or
an external LLM. It is intentionally not a production catalog.
"""

from dataclasses import dataclass
import json
from pathlib import Path

from agent.shopping_agent import ShoppingAgent
from evaluation.scenarios import evaluate_response
from guardrails.policy import GuardrailPolicy
from models.conversation import ChatRequest, ProductCard
from rag.platform import platform_documents
from rag.retrieve import KnowledgeRetriever
from tools.knowledge_tools import KnowledgeTools
from tools.registry import ToolRegistry
from business.product_discovery import ProductDiscovery


@dataclass
class FixtureCatalog:
    products: tuple[ProductCard, ...] = (
        ProductCard(product_id="fixture-vitamin-c", name="GlowUp Vitamin C Serum", price=250000, available=True),
        ProductCard(product_id="fixture-moisturizer", name="GlowUp Hydrating Cream", price=320000, available=True),
        ProductCard(product_id="fixture-sunscreen", name="GlowUp Daily Sunscreen", price=280000, available=True),
    )

    def search(self, query: str) -> list[ProductCard]:
        terms = {part.lower() for part in query.split() if len(part) >= 2}
        if not terms or any("xyz_khong_ton_tai" in term for term in terms):
            return []
        results = []
        for product in self.products:
            haystack = f"{product.name} {product.product_id}".lower()
            if any(term in haystack for term in terms):
                results.append(product)
        # The fixture has a small fallback for natural-language beauty queries.
        if not results and any(term in query.lower() for term in ("serum", "sản phẩm", "da", "kem")):
            results = list(self.products[:2])
        return results

    def get_product_detail(self, product_slug_or_id: str) -> dict:
        return {"id": product_slug_or_id, "name": "Fixture product", "variants": []}

    def list_active_promotions(self) -> dict:
        return {"vouchers": [], "flash_sales": []}

    def get_order_status(self, order_code: str) -> dict:
        return {"order_code": order_code, "status": "unknown"}

    def get_cart_summary(self, *, auth_header: str | None = None) -> dict:
        return {"authenticated": bool(auth_header), "items": [], "total": 0}


def main() -> int:
    catalog = FixtureCatalog()
    retriever = KnowledgeRetriever()
    retriever.replace(platform_documents())
    registry = ToolRegistry(ProductDiscovery(catalog.search), KnowledgeTools(retriever), catalog)
    agent = ShoppingAgent(tools=registry, guardrails=GuardrailPolicy())
    raw = json.loads((Path(__file__).with_name("dataset.json")).read_text(encoding="utf-8"))

    passed = 0
    for index, item in enumerate(raw):
        response = agent.respond(ChatRequest(conversation_id=f"sim-{index}", message=item["message"]))
        result = evaluate_response(
            type("Scenario", (), item)(),
            message=response.message,
            products=response.products,
            tool_calls=response.tool_calls,
        )
        passed += int(result.passed)
        if not result.passed:
            print(f"FAIL {result.scenario}: {result.detail}")
    total = len(raw)
    print(f"Simulated AI benchmark: {passed}/{total} ({passed / total:.1%})")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
