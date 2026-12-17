import asyncio
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI
from fastapi import Request
from time import perf_counter

from app.chat_api import router as chat_router
from bootstrap import bootstrap_runtime
from observability.store import SqliteFeedbackStore
from context_store import SqliteCustomerContextStore


async def _periodic_sync(knowledge_sync, interval_seconds: int) -> None:
    while True:
        await asyncio.sleep(interval_seconds)
        try:
            await asyncio.to_thread(knowledge_sync.sync)
        except Exception:
            pass


@asynccontextmanager
async def lifespan(app: FastAPI):
    knowledge_sync = getattr(app.state, "knowledge_sync", None)
    sync_interval = getattr(app.state, "sync_interval_seconds", 0)
    sync_task: asyncio.Task[None] | None = None

    if knowledge_sync is not None:
        try:
            await asyncio.to_thread(knowledge_sync.sync)
        except Exception:
            # Best-effort startup sync; service still boots if backend is starting up.
            pass
        if sync_interval > 0:
            sync_task = asyncio.create_task(_periodic_sync(knowledge_sync, sync_interval))

    try:
        yield
    finally:
        if sync_task is not None:
            sync_task.cancel()
            with suppress(asyncio.CancelledError):
                await sync_task
        store = getattr(app.state, "conversation_store", None)
        if store is not None:
            store.close()
        feedback_store = getattr(app.state, "feedback_store", None)
        if feedback_store is not None:
            feedback_store.close()
        context_store = getattr(app.state, "customer_context_store", None)
        if context_store is not None:
            context_store.close()


def create_app(*, demo: bool | None = None) -> FastAPI:
    runtime = bootstrap_runtime(demo=demo)
    app = FastAPI(title="Cosmetic Shop AI", version="0.1.0", lifespan=lifespan)
    app.state.shopping_agent = runtime.shopping_agent
    app.state.conversation_store = runtime.conversations
    app.state.knowledge_sync = runtime.knowledge_sync
    app.state.sync_interval_seconds = runtime.settings.sync_interval_seconds
    app.state.feedback_store = SqliteFeedbackStore(runtime.settings.state_db or "ai_state.sqlite3")
    app.state.customer_context_store = SqliteCustomerContextStore(
        runtime.settings.state_db or "ai_state.sqlite3"
    )
    app.include_router(chat_router)

    @app.middleware("http")
    async def request_trace(request: Request, call_next):
        started = perf_counter()
        response = await call_next(request)
        response.headers["X-AI-Latency-Ms"] = f"{(perf_counter() - started) * 1000:.1f}"
        return response

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "ai"}

    return app


app = create_app()
