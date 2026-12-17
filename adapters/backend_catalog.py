import json
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from models.conversation import ProductCard


class BackendCatalogAdapter:
    """Read-only adapter to the existing commerce backend APIs."""

    def __init__(self, base_url: str = "http://localhost:5000", timeout_seconds: float = 15.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    def _get_json(self, path: str, *, auth_header: str | None = None) -> dict:
        headers = {"Accept": "application/json"}
        if auth_header:
            headers["Authorization"] = auth_header
        request = Request(f"{self.base_url}{path}", headers=headers)
        with urlopen(request, timeout=self.timeout_seconds) as response:
            return json.loads(response.read().decode("utf-8"))

    def search(self, query: str) -> list[ProductCard]:
        products = self.fetch_products(search=query, limit=6)
        return [self._to_card(product) for product in products]

    def fetch_products(self, *, search: str = "", page: int = 1, limit: int = 100) -> list[dict]:
        params = urlencode({"search": search, "page": page, "limit": limit})
        payload = self._get_json(f"/api/products/?{params}")
        return payload.get("data", {}).get("products", [])

    def get_product_detail(self, product_slug_or_id: str) -> dict:
        slug_or_id = quote(product_slug_or_id.strip(), safe="")
        payload = self._get_json(f"/api/products/{slug_or_id}")
        product = payload.get("data", {}).get("product") or payload.get("data") or {}
        variants = [
            {
                "variant_id": str(v.get("id", "")),
                "name": str(v.get("name", "")),
                "price": float(v.get("discountPrice") or v.get("price") or 0),
                "stock": int(v.get("stock") or 0),
                "available": bool(v.get("isActive", True) and int(v.get("stock") or 0) > 0),
            }
            for v in (product.get("variants") or [])
            if v.get("isActive", True)
        ]
        return {
            "id": str(product.get("id", "")),
            "name": str(product.get("name", "")),
            "slug": str(product.get("slug", "")),
            "brandName": str(product.get("brandName") or ""),
            "description": str(product.get("description") or ""),
            "variants": variants,
        }

    def list_active_promotions(self) -> dict:
        vouchers: list = []
        flash_sales: list = []
        try:
            v_payload = self._get_json("/api/vouchers/public")
            data = v_payload.get("data")
            vouchers = data.get("vouchers", []) if isinstance(data, dict) else (data or [])
        except Exception:
            pass
        try:
            f_payload = self._get_json("/api/flash-sales/active")
            data = f_payload.get("data")
            flash_sales = data.get("flashSales", []) if isinstance(data, dict) else (data or [])
        except Exception:
            pass
        return {"vouchers": vouchers, "flash_sales": flash_sales}

    def get_order_status(self, order_code: str) -> dict:
        code = quote(order_code.strip(), safe="")
        payload = self._get_json(f"/api/orders/track/{code}")
        order = payload.get("data", {}).get("order") or payload.get("data") or {}
        return {
            "order_code": str(order.get("orderCode") or order.get("code") or order_code),
            "status": str(order.get("status") or ""),
            "payment_status": str(order.get("paymentStatus") or ""),
            "shipping_status": str(order.get("shippingStatus") or ""),
            "total_amount": float(order.get("totalAmount") or order.get("total") or 0),
            "updated_at": str(order.get("updatedAt") or ""),
        }

    def get_cart_summary(self, *, auth_header: str | None = None) -> dict:
        if not auth_header:
            return {
                "authenticated": False,
                "items": [],
                "message": "Vui lòng đăng nhập để xem giỏ hàng.",
            }
        payload = self._get_json("/api/cart", auth_header=auth_header)
        data = payload.get("data") or {}
        items = data.get("items") or []
        return {
            "authenticated": True,
            "items": items,
            "total": float(data.get("total") or data.get("totalAmount") or 0),
        }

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

    def get_product_detail(self, product_slug_or_id: str) -> dict:
        return {
            "id": product_slug_or_id or "demo-product-001",
            "name": "Demo Vitamin C Serum",
            "slug": product_slug_or_id or "demo-vitamin-c-serum",
            "brandName": "GlowUp",
            "description": "Serum vitamin C làm sáng da (demo).",
            "variants": [
                {
                    "variant_id": "demo-variant-001",
                    "name": "30ml",
                    "price": 250000.0,
                    "stock": 10,
                    "available": True,
                }
            ],
        }

    def list_active_promotions(self) -> dict:
        return {
            "vouchers": [{"code": "GLOW10", "discount": "10%"}],
            "flash_sales": [],
        }

    def get_order_status(self, order_code: str) -> dict:
        return {
            "order_code": order_code,
            "status": "shipping",
            "payment_status": "paid",
            "shipping_status": "in_transit",
            "total_amount": 250000.0,
            "updated_at": "2026-12-13T00:00:00Z",
        }

    def get_cart_summary(self, *, auth_header: str | None = None) -> dict:
        if not auth_header:
            return {
                "authenticated": False,
                "items": [],
                "message": "Vui lòng đăng nhập để xem giỏ hàng.",
            }
        return {
            "authenticated": True,
            "items": [{"variant_id": "demo-variant-001", "quantity": 1}],
            "total": 250000.0,
        }
