from bootstrap import build_tool_registry


def test_registry_exposes_business_tools_without_exposing_adapters() -> None:
    registry = build_tool_registry(demo=True)
    products = registry.search_products("kem dưỡng")
    assert products[0].product_id == "demo-product-001"
    assert registry.search_knowledge("da dầu") == []


def test_registry_exposes_all_seven_lifecycle_tools() -> None:
    registry = build_tool_registry(demo=True)
    names = {tool["name"] for tool in registry.definitions()}
    assert names == {
        "search_products",
        "search_knowledge",
        "prepare_add_to_cart",
        "get_product_detail",
        "list_active_promotions",
        "get_order_status",
        "get_cart_summary",
    }

    detail = registry.invoke("get_product_detail", {"product_slug_or_id": "demo-vitamin-c"})
    assert detail["variants"][0]["variant_id"] == "demo-variant-001"

    promos = registry.invoke("list_active_promotions", {})
    assert promos["vouchers"][0]["code"] == "GLOW10"

    order = registry.invoke("get_order_status", {"order_code": "ORD-001"})
    assert order["order_code"] == "ORD-001"

    guest_cart = registry.invoke("get_cart_summary", {})
    assert guest_cart["authenticated"] is False

    user_cart = registry.invoke("get_cart_summary", {"auth_header": "Bearer token"})
    assert user_cart["authenticated"] is True
