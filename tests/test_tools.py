from tools.registry import build_tool_registry


def test_registry_exposes_business_tools_without_exposing_adapters() -> None:
    registry = build_tool_registry(demo=True)
    products = registry.search_products("kem dưỡng")
    assert products[0].product_id == "demo-product-001"
    assert registry.search_knowledge("da dầu") == []

