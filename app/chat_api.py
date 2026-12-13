from fastapi import APIRouter, Request

from models.conversation import ChatRequest, ChatResponse

router = APIRouter(prefix="/api/ai", tags=["ai"])


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    agent = request.app.state.shopping_agent
    return agent.respond(payload)

