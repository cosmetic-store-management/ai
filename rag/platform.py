import re

from rag.models import KnowledgeDocument

_PLATFORM_PATTERNS = (
    re.compile(r"\bnền\s*tảng\b", re.IGNORECASE),
    re.compile(r"\bglow\s*up\b", re.IGNORECASE),
    re.compile(r"\b(?:shop|cửa\s*hàng|trang\s*web|website)\s*(?:này\s*)?(?:là\s*gì|bán\s*gì|ở\s*đâu|uy\s*tín)\b", re.IGNORECASE),
    re.compile(r"\b(?:chính\s*sách|quy\s*định)\b", re.IGNORECASE),
    re.compile(r"\b(?:đổi\s*trả|hoàn\s*tiền|bảo\s*hành)\b", re.IGNORECASE),
    re.compile(r"\b(?:thanh\s*toán|chuyển\s*khoản|cod|vietqr)\b", re.IGNORECASE),
    re.compile(r"\b(?:vận\s*chuyển|giao\s*hàng|phí\s*ship|ship)\b", re.IGNORECASE),
    re.compile(r"\b(?:cách\s*đặt\s*hàng|đặt\s*mua\s*như\s*thế\s*nào|hướng\s*dẫn\s*mua)\b", re.IGNORECASE),
    re.compile(r"\b(?:hotline|liên\s*hệ|hỗ\s*trợ|chăm\s*sóc\s*khách\s*hàng|cskh)\b", re.IGNORECASE),
)


def platform_documents() -> list[KnowledgeDocument]:
    return [
        KnowledgeDocument(
            document_id="platform:about",
            scope="platform",
            text=(
                "GlowUp Cosmetics là nền tảng thương mại điện tử chuyên phân phối mỹ phẩm chính hãng "
                "(chăm sóc da, trang điểm, chống nắng). Hệ thống hỗ trợ tư vấn sản phẩm, tìm kiếm theo "
                "nhu cầu da, áp dụng voucher/flash sale và theo dõi đơn hàng trực tuyến."
            ),
            metadata={"topic": "about", "source": "platform.docs"},
        ),
        KnowledgeDocument(
            document_id="platform:ordering",
            scope="platform",
            text=(
                "Hướng dẫn đặt hàng tại GlowUp Cosmetics: chọn sản phẩm và biến thể phù hợp, thêm vào "
                "giỏ hàng (trên trợ lý AI cần bấm nút Xác nhận thêm vào giỏ), kiểm tra ưu đãi/voucher và "
                "hoàn tất thanh toán. Có thể tra cứu tiến độ xử lý tại mục Theo dõi đơn hàng bằng mã đơn."
            ),
            metadata={"topic": "ordering", "source": "platform.docs"},
        ),
        KnowledgeDocument(
            document_id="platform:payment",
            scope="platform",
            text=(
                "Phương thức thanh toán tại GlowUp Cosmetics: hỗ trợ thanh toán khi nhận hàng (COD) và "
                "thanh toán trực tuyến (chuyển khoản VietQR / cổng thanh toán điện tử được tích hợp trên "
                "trang thanh toán). Trợ lý AI không tự ý thực hiện thanh toán thay khách hàng."
            ),
            metadata={"topic": "payment", "source": "platform.docs"},
        ),
        KnowledgeDocument(
            document_id="platform:shipping",
            scope="platform",
            text=(
                "Chính sách vận chuyển: đơn hàng được xử lý và bàn giao cho đơn vị vận chuyển (GHN). "
                "Phí giao hàng và thời gian dự kiến được tính tự động tại bước Checkout theo địa chỉ nhận hàng."
            ),
            metadata={"topic": "shipping", "source": "platform.docs"},
        ),
        KnowledgeDocument(
            document_id="platform:returns",
            scope="platform",
            text=(
                "Chính sách đổi trả & hoàn tiền: hỗ trợ tiếp nhận yêu cầu đổi trả khi sản phẩm lỗi từ nhà "
                "sản xuất, hư hỏng trong quá trình vận chuyển hoặc giao sai mẫu/biến thể. Vui lòng giữ "
                "nguyên tem nhãn, bao bì và liên hệ bộ phận hỗ trợ kèm mã đơn hàng để được xử lý."
            ),
            metadata={"topic": "returns", "source": "platform.docs"},
        ),
        KnowledgeDocument(
            document_id="platform:support",
            scope="platform",
            text=(
                "Kênh liên hệ và hỗ trợ khách hàng (CSKH) GlowUp Cosmetics: Hotline 1900 1234 hoặc mục "
                "Trung tâm hỗ trợ (FAQ) trên website. Khi cần tra cứu đơn hàng cụ thể, vui lòng cung cấp mã đơn hàng."
            ),
            metadata={"topic": "support", "source": "platform.docs"},
        ),
    ]


def is_platform_query(message: str) -> bool:
    if not message or not message.strip():
        return False
    return any(pattern.search(message) for pattern in _PLATFORM_PATTERNS)
