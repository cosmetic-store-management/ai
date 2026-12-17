from collections.abc import Callable
from typing import Protocol

from business.product_discovery import ProductDiscovery
from models.actions import AddToCartAction, PendingAction
from models.conversation import ProductCard
from tools.cart_tools import CartTools
from tools.knowledge_tools import KnowledgeTools

SearchProducts = Callable[[str], list[ProductCard]]


class CatalogReader(Protocol):
    def get_product_detail(self, product_slug_or_id: str) -> dict: ...
    def list_active_promotions(self) -> dict: ...
    def get_order_status(self, order_code: str) -> dict: ...
    def get_cart_summary(self, *, auth_header: str | None = None) -> dict: ...


class ToolRegistry:
    def __init__(
        self,
        product_discovery: ProductDiscovery,
        knowledge: KnowledgeTools,
        catalog: CatalogReader | None = None,
    ) -> None:
        self.product_discovery = product_discovery
        self.knowledge = knowledge
        self._catalog = catalog

    def search_products(self, query: str) -> list[ProductCard]:
        return self.product_discovery.search(query)

    def search_knowledge(self, query: str, scope: str = "products") -> list[dict]:
        return self.knowledge.search_knowledge(query, scope)

    def prepare_add_to_cart(self, variant_id: str, product_name: str, quantity: int = 1) -> PendingAction:
        return CartTools.prepare_add_to_cart(
            AddToCartAction(variant_id=variant_id, product_name=product_name, quantity=quantity)
        )

    def get_product_detail(self, product_slug_or_id: str) -> dict:
        if self._catalog is None:
            raise RuntimeError("Catalog adapter is not configured")
        return self._catalog.get_product_detail(product_slug_or_id)

    def list_active_promotions(self) -> dict:
        if self._catalog is None:
            raise RuntimeError("Catalog adapter is not configured")
        return self._catalog.list_active_promotions()

    def get_order_status(self, order_code: str) -> dict:
        if self._catalog is None:
            raise RuntimeError("Catalog adapter is not configured")
        return self._catalog.get_order_status(order_code)

    def get_cart_summary(self, auth_header: str | None = None) -> dict:
        if self._catalog is None:
            raise RuntimeError("Catalog adapter is not configured")
        return self._catalog.get_cart_summary(auth_header=auth_header)

    def definitions(self) -> list[dict]:
        return [
            {
                "name": "search_products",
                "description": "Search active products in the commerce catalog.",
                "parameters": {"query": "string"},
            },
            {
                "name": "search_knowledge",
                "description": "Search grounded store knowledge.",
                "parameters": {"query": "string", "scope": "string"},
            },
            {
                "name": "prepare_add_to_cart",
                "description": "Prepare a pending add-to-cart action requiring explicit user confirmation.",
                "parameters": {
                    "variant_id": "string",
                    "product_name": "string",
                    "quantity": "integer",
                },
            },
            {
                "name": "get_product_detail",
                "description": "Get detailed product info, ingredients/description, and active variants with stock.",
                "parameters": {"product_slug_or_id": "string"},
            },
            {
                "name": "list_active_promotions",
                "description": "List public vouchers and active flash sales.",
                "parameters": {},
            },
            {
                "name": "get_order_status",
                "description": "Track order, payment, and shipping status by order code.",
                "parameters": {"order_code": "string"},
            },
            {
                "name": "get_cart_summary",
                "description": "Read the user's current shopping cart items and total.",
                "parameters": {},
            },
        ]

    def invoke(self, name: str, arguments: dict) -> object:
        if name == "search_products":
            return self.search_products(str(arguments.get("query", "")))
        if name == "search_knowledge":
            return self.search_knowledge(
                str(arguments.get("query", "")),
                str(arguments.get("scope", "products")),
            )
        if name == "prepare_add_to_cart":
            return self.prepare_add_to_cart(
                str(arguments.get("variant_id", "")),
                str(arguments.get("product_name", "")),
                int(arguments.get("quantity", 1)),
            )
        if name == "get_product_detail":
            return self.get_product_detail(str(arguments.get("product_slug_or_id", "")))
        if name == "list_active_promotions":
            return self.list_active_promotions()
        if name == "get_order_status":
            return self.get_order_status(str(arguments.get("order_code", "")))
        if name == "get_cart_summary":
            return self.get_cart_summary(arguments.get("auth_header"))
        raise ValueError(f"Unknown tool: {name}")
