import re

from routing.plans import RequestPlan


class RequestClassifier:
    """Small deterministic router for the bounded shopping-agent contract."""

    _GREETING = re.compile(r"^\s*(xin chào|chào|hello|hi|hey)\b", re.IGNORECASE)
    _CART = re.compile(r"(thêm|add).*(giỏ|cart)|mua luôn|đặt mua", re.IGNORECASE)
    _ORDER = re.compile(r"(đơn hàng|đơn|order)\s*[#:A-Za-z0-9-]+", re.IGNORECASE)
    _POLICY = re.compile(r"(đổi trả|hoàn tiền|vận chuyển|thanh toán|chính sách)", re.IGNORECASE)
    _DETAIL = re.compile(r"(còn hàng|tồn kho|thành phần|dung tích|chi tiết)", re.IGNORECASE)
    _VAGUE = re.compile(r"^\s*(tư vấn|gợi ý) cho tôi một sản phẩm tốt\s*$", re.IGNORECASE)

    def classify(self, message: str) -> RequestPlan:
        text = message.strip()
        if self._GREETING.match(text):
            return RequestPlan(intent="greeting", mode="direct", tools=[])
        if self._CART.search(text):
            return RequestPlan(
                intent="search_and_add_to_cart",
                mode="sequence",
                tools=["search_products", "prepare_add_to_cart"],
                requires_confirmation=True,
            )
        if self._ORDER.search(text):
            return RequestPlan(intent="order_tracking", mode="direct", tools=["get_order_status"])
        if self._POLICY.search(text):
            return RequestPlan(intent="policy", mode="direct", tools=["search_knowledge"])
        if self._DETAIL.search(text):
            return RequestPlan(intent="product_detail", mode="direct", tools=["get_product_detail"])
        if self._VAGUE.match(text):
            return RequestPlan(intent="clarification", mode="direct", tools=[], requires_clarification=True)
        return RequestPlan(intent="product_discovery", mode="direct", tools=["search_products"])
