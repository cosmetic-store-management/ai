# AI System Design — Closed Lifecycle

## 1. Mục tiêu và giới hạn

AI phục vụ một storefront và một cửa hàng mỹ phẩm. Mục tiêu là giúp khách
hàng tìm, hiểu và chọn sản phẩm đúng dữ liệu; không xây một nền tảng AI tổng
quát.

Mức dừng là **L3 bounded single agent**. Một Shopping Agent được phép gọi các
Tool đã khai báo, tối đa một số bước cố định, sau đó trả grounded answer hoặc
fallback.

## 2. Ownership

| Năng lực | Chủ sở hữu | AI được phép |
|---|---|---|
| Product, variant, price | Commerce Backend | đọc qua adapter/tool |
| Inventory | Commerce Backend | đọc tức thời khi cần |
| Cart mutation | Commerce Backend | chuẩn bị, yêu cầu xác nhận, gọi endpoint |
| Order/payment/shipping | Commerce Backend | đọc trạng thái qua tool |
| Store policy | AI Knowledge Projection | trả lời từ tài liệu curated |
| Conversation context | AI Conversation Store | lưu/load message |
| Agent decision | Shopping Agent | quyết định trong tool allowlist |
| Prompt safety/output safety | AI Guardrails | chặn, làm sạch, fallback |
| Quality measurement | AI Evaluation | chạy offline/live benchmark |

## 3. Module map

```text
frontend
  -> ai/app (HTTP delivery)
      -> agent (one decision-maker)
          -> tools (allowlist + contracts)
              -> business (use-case capabilities)
              -> adapters (backend/LLM)
              -> rag (knowledge projection/retrieval)
      -> conversation (session persistence)
      -> guardrails (input/output policy)
      -> evaluation (quality feedback)
```

`bootstrap.py` là composition root duy nhất. Module không được tự tạo adapter
hoặc đọc environment rải rác. Adapter là seam thay thế được; business không
phụ thuộc FastAPI, LangChain, database client hay Qdrant.

## 4. Nghiệp vụ được hỗ trợ

### Discovery

Tìm sản phẩm theo nhu cầu, loại da, concern, ngân sách, thương hiệu và thuộc
tính catalog.

### Advice

Đặt câu hỏi bổ sung, gợi ý tối đa một shortlist nhỏ và nêu lý do dựa trên dữ
liệu sản phẩm. Không chẩn đoán bệnh hoặc cam kết hiệu quả y khoa.

### Store knowledge

Trả lời giới thiệu shop, đặt hàng, thanh toán, vận chuyển, đổi trả và liên hệ
từ platform documents.

### Commerce assistance

Đọc chi tiết sản phẩm, khuyến mãi, giỏ hàng và trạng thái đơn khi có quyền.

### Controlled mutation

Chuẩn bị `PendingAction` cho add-to-cart. Frontend hiển thị xác nhận; backend
mới là nơi thực thi và trả kết quả cuối cùng.

## 5. Request state machine

```text
RECEIVED
  -> VALIDATED
  -> CONTEXT_LOADED
  -> DECIDING
  -> TOOL_RUNNING
  -> OBSERVED
  -> DECIDING (bounded loop)
  -> CONFIRMATION_REQUIRED (mutation)
  -> ANSWER_VALIDATED
  -> PERSISTED
  -> RESPONDED

Any state -> FALLBACK on timeout, invalid tool result, unavailable backend,
or unsupported request.
```

## 6. Data lifecycle

```text
Commerce Backend / curated policy
  -> fetch
  -> normalize
  -> validate
  -> build documents
  -> replace knowledge projection atomically
  -> retrieve during chat
```

Chat không crawl hoặc index đồng bộ. Nếu projection lỗi, chat vẫn có thể dùng
live backend tools; nếu live backend lỗi, AI không được biến dữ liệu cũ thành
giá/tồn kho hiện tại.

## 7. Operational lifecycle

Startup phải validate config, initialize adapters, initialize stores, sync
knowledge best-effort và expose `/health`. Runtime phải có timeout, bounded
retry, structured error và fallback. Shutdown phải dừng periodic sync và đóng
conversation store.

## 8. Closed-loop improvement

```text
request/trace/feedback
  -> evaluation dataset
  -> regression run
  -> sửa tool/prompt/policy/knowledge
  -> deploy
  -> benchmark lại
```

Không tối ưu model trước khi xác định lỗi thuộc dữ liệu, tool, backend,
prompt hay giao diện.

## 8.1 User data and dataset separation

User-provided preferences are optional Customer Context and require consent for
persistent storage. Conversation traces and feedback are operational signals;
they are not automatically training data. Only anonymized, reviewed traces or
synthetic cases may enter the committed Evaluation Dataset. The current
fixtures live in `ai/datasets/`.

## 9. Tiêu chí hoàn tất L3

- Chat end-to-end từ storefront tới AI và backend.
- Search trả product thật; giá/tồn kho không lấy từ hallucination.
- Platform policy trả từ knowledge projection.
- Conversation được lưu bền vững.
- Add-to-cart yêu cầu confirmation và backend trả kết quả thật.
- LLM/backend timeout có fallback.
- Có log request/tool/error và evaluation regression.
- Không có agent thứ hai; không có autonomous payment/checkout.

Khi toàn bộ tiêu chí trên đạt, dừng mở rộng AI. Chỉ đổi kiến trúc nếu quy mô,
workflow hoặc số tenant thực sự vượt qua năng lực single agent.
