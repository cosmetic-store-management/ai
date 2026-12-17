from routing.classifier import RequestClassifier


def test_classifier_identifies_greeting_as_direct_without_tools() -> None:
    plan = RequestClassifier().classify("xin chào")

    assert plan.intent == "greeting"
    assert plan.mode == "direct"
    assert plan.tools == []


def test_classifier_identifies_product_discovery_as_direct() -> None:
    plan = RequestClassifier().classify("Tìm serum vitamin C")

    assert plan.intent == "product_discovery"
    assert plan.mode == "direct"
    assert plan.tools == ["search_products"]


def test_classifier_identifies_search_and_cart_as_sequence() -> None:
    plan = RequestClassifier().classify("Tìm kem dưỡng rồi thêm vào giỏ")

    assert plan.intent == "search_and_add_to_cart"
    assert plan.mode == "sequence"
    assert plan.tools == ["search_products", "prepare_add_to_cart"]
    assert plan.requires_confirmation is True
