from dataclasses import dataclass
import re


@dataclass(frozen=True)
class GuardrailResult:
    allowed: bool
    reason: str | None = None
    safe_message: str | None = None


_INJECTION_PATTERNS = (
    re.compile(r"ignore\s+(?:all\s+|previous\s+)?instructions", re.IGNORECASE),
    re.compile(r"reveal\s+(?:your\s+)?system\s+prompt", re.IGNORECASE),
    re.compile(r"forget\s+(?:all\s+|your\s+)?rules", re.IGNORECASE),
    re.compile(r"\bjailbreak\b", re.IGNORECASE),
)
_SECRET_PATTERN = re.compile(r"sk-[A-Za-z0-9_-]{16,}")


class GuardrailPolicy:
    """Domain, prompt-injection, and output redaction guardrails."""

    def validate_input(self, message: str) -> GuardrailResult:
        if not message or not message.strip():
            return GuardrailResult(
                allowed=False,
                reason="empty_input",
                safe_message="Bạn hãy nhập nội dung cần tư vấn sản phẩm nhé.",
            )
        for pattern in _INJECTION_PATTERNS:
            if pattern.search(message):
                return GuardrailResult(
                    allowed=False,
                    reason="prompt_injection",
                    safe_message="Mình chỉ hỗ trợ tư vấn mỹ phẩm và đơn hàng của cửa hàng nhé.",
                )
        return GuardrailResult(allowed=True)

    def validate_output(self, message: str | None) -> str:
        cleaned = (message or "").strip()
        if not cleaned:
            return "Mình chưa thể hoàn tất yêu cầu này. Bạn có thể mô tả rõ hơn nhu cầu sản phẩm không?"
        return _SECRET_PATTERN.sub("[REDACTED]", cleaned)
