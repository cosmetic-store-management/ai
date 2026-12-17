from fastapi import APIRouter, Request

from models.conversation import ChatRequest, ChatResponse
from models.feedback import FeedbackRequest
from models.customer_context import CustomerContextRequest, CustomerContextResponse

router = APIRouter(prefix="/api/ai", tags=["ai"])


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    agent = request.app.state.shopping_agent
    if payload.auth_header is None:
        auth = request.headers.get("authorization")
        if auth:
            payload = payload.model_copy(update={"auth_header": auth})
    return agent.respond(payload)


@router.post("/sync")
def sync_knowledge(request: Request) -> dict[str, int | str]:
    knowledge_sync = getattr(request.app.state, "knowledge_sync", None)
    if knowledge_sync is None:
        return {"synced_documents": 0, "mode": "demo"}
    count = knowledge_sync.sync()
    return {"synced_documents": count, "mode": "backend"}


@router.post("/feedback", status_code=204)
def feedback(payload: FeedbackRequest, request: Request) -> None:
    store = getattr(request.app.state, "feedback_store", None)
    if store is not None:
        store.record(
            conversation_id=payload.conversation_id,
            rating=payload.rating,
            comment=payload.comment,
        )


@router.post("/context", response_model=CustomerContextResponse)
def save_customer_context(
    payload: CustomerContextRequest, request: Request
) -> CustomerContextResponse:
    store = getattr(request.app.state, "customer_context_store", None)
    if store is not None:
        store.save(payload)
    return CustomerContextResponse(
        conversation_id=payload.conversation_id,
        stored=bool(payload.consent and store is not None),
    )
