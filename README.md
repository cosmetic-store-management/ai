# AI Shopping Assistant

Bounded single-agent L3 application for the cosmetic shop.

## Architecture

```text
FastAPI delivery
  -> Shopping agent
  -> Tools
  -> Business capabilities
  -> Adapters (LLM/backend/RAG)
```

The AI module does not own catalog, inventory, cart, order, or payment truth. Those remain in `backend/`. The `rag/` package owns the knowledge pipeline and exposes retrieval through one interface.

## Current status

- Framework-neutral shopping-agent contract.
- Explicit agent state and tool contracts.
- Centralized RAG interface.
- Deterministic fallback when no LLM adapter is configured.
- FastAPI endpoint can be added without leaking framework concerns into business logic.

The default catalog adapter calls the existing backend at `BACKEND_URL`. Tests use
`create_app(demo=True)` and never depend on a running commerce backend.

Catalog knowledge is synchronized separately through `CatalogKnowledgeSync`;
the chat path only reads the current knowledge projection.

For a durable local run, configure an AI state database and inject
`SqliteConversationStore`; the default test path remains in-memory.

```bash
set AI_STATE_DB=ai-state.sqlite3
uvicorn app.main:app --reload --port 8001
```

Optional agent runtime dependencies:

```bash
pip install -e ".[agent]"
```

To enable the real LLM loop:

```bash
set AI_LLM_PROVIDER=langchain-openai
set OPENAI_API_KEY=your-key
set OPENAI_MODEL=gpt-4o-mini
```

Docker installs the optional agent runtime, but keeps the provider disabled
unless `AI_LLM_PROVIDER=langchain-openai` is explicitly configured.

## Run later

```bash
cd ai
python -m venv .venv
.venv\Scripts\activate
pip install -e .
uvicorn app.main:app --reload --port 8001
```

