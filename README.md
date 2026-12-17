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

The AI module does not own catalog, inventory, cart, order, or payment truth.
Those remain in the separately deployed Commerce Backend. The `rag/` package
owns the knowledge pipeline and exposes retrieval through one interface.

## Current status

- Framework-neutral shopping-agent contract.
- Explicit agent state and tool contracts.
- Centralized RAG interface.
- Deterministic fallback when no LLM adapter is configured.
- FastAPI delivery, startup sync, periodic sync, PostgreSQL/SQLite conversation
  adapters, Qdrant retrieval adapter, guardrails, evaluation and confirmation
  UI are present.
- Deterministic request classification with explicit direct/sequence planning
  is available before tool execution.
- The canonical ownership and stop criteria are in `docs/SYSTEM-DESIGN.md`.

The default catalog adapter calls the Commerce Backend at `BACKEND_URL`. Tests
use `create_app(demo=True)` and never depend on a running commerce backend.

Catalog knowledge is synchronized separately through `CatalogKnowledgeSync`;
the chat path only reads the current knowledge projection.

For a durable local run, configure `AI_STATE_DB`. For a deployed run, configure
`AI_DATABASE_URL` for `PostgresConversationStore` and `QDRANT_URL` for
persistent retrieval. The AI database is an AI-owned persistence store; it does
not replace the Commerce Backend database.

```bash
set AI_STATE_DB=ai-state.sqlite3
set BACKEND_URL=http://localhost:3001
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

Docker installs the optional agent runtime. The provider is enabled when
`AI_LLM_PROVIDER=langchain-openai` and the provider credentials are present.

## Definition of done

The AI is considered complete for the current one-store scope when the L3
criteria in `docs/SYSTEM-DESIGN.md` pass. The target is a reliable shopping
assistant, not a general autonomous agent platform.

## Independent deployment

```bash
cd ai
python -m venv .venv
.venv\Scripts\activate
pip install -e .
uvicorn app.main:app --reload --port 8001
```

Docker:

```bash
docker build -t cosmetic-shop-ai .
docker run --env-file .env.docker -p 8001:8001 cosmetic-shop-ai
```

Required production contract:

```env
BACKEND_URL=https://api.example.com
AI_DATABASE_URL=postgresql://...
QDRANT_URL=https://qdrant.example.com
```

Do not copy Backend or Frontend source into this image. AI talks to Commerce
Backend over HTTP only.

