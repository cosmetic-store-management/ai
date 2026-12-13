import json
import os
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from models.conversation import ProductCard


class BackendCatalogAdapter:
    """Read-only adapter to the existing commerce backend catalog API."""

    def __init__(self, base_url: str | None = None, timeout_seconds: float = 5.0) -> None:
        self.base_url = (base_url or os.getenv("BACKEND_URL", "http://localhost:5000")).rstrip("/")
        self.timeout_seconds = timeout_seconds

    def search(self, query: str) -> list[ProductCard]:
        products = self.fetch_products(search=query, limit=6)
        return [self._to_card(product) for product in products]

    def fetch_products(self, *, search: str = "", page: int = 1, limit: int = 100) -> list[dict]:
        params = urlencode({"search": search, "page": page, "limit": limit})
        request = Request(
            f"{self.base_url}/api/products/?{params}",
            headers={"Accept": "application/json"},
        )
        with urlopen(request, timeout=self.timeout_seconds) as response:
            payload = json.loads(response.read().decode("utf-8"))
        return payload.get("data", {}).get("products", [])

    @staticmethod
    def _to_card(product: dict) -> ProductCard:
        variants = product.get("variants") or []
        active_variants = [variant for variant in variants if variant.get("isActive", True)]
        prices = [
            float(variant.get("discountPrice") or variant.get("price") or 0)
            for variant in active_variants
        ]
        stock = sum(int(variant.get("stock") or 0) for variant in active_variants)
        return ProductCard(
            product_id=str(product.get("id")),
            name=str(product.get("name", "")),
            price=min(prices) if prices else float(product.get("minPrice") or 0),
            available=bool(product.get("isActive", True) and stock > 0),
        )


class DemoCatalogAdapter:
    def search(self, query: str) -> list[ProductCard]:
        if not query.strip():
            return []
        return [
            ProductCard(
                product_id="demo-product-001",
                name="Demo product — catalog adapter pending",
                price=0,
                available=True,
            )
        ]

