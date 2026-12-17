# AI application architecture

Canonical design: see [SYSTEM-DESIGN.md](SYSTEM-DESIGN.md),
[RESPONSIBILITIES.md](RESPONSIBILITIES.md), and the project
[GLOSSARY.md](../../GLOSSARY.md).

## Decision

The AI application is a modular monolith containing one bounded single agent (L3). It is not the owner of commerce truth: the backend owns products, prices, inventory, cart, orders, and payments.

The request lifecycle is explicit: `Intake -> Guard -> Classify -> Plan ->
Execute -> Ground -> Respond -> Observe`. `Classify` produces a `RequestPlan`
with an intent and either `direct` or `sequence` mode. A direct request uses
one planned tool; a sequence request executes in order and pauses before any
cart mutation for customer confirmation.

```text
Frontend
  -> Backend commerce API
  -> AI /api/ai/chat
       -> Shopping Agent
            -> Tools
                 -> business capabilities
                 -> RAG
                 -> backend adapters
```

## Modules

- `bootstrap.py`: single global composition root, dependency wiring, and environment config loader (`AISettings`, `bootstrap_runtime`). Subdirectories use PEP 420 implicit namespace packages (no scattered `__init__.py` files).
- `app`: HTTP delivery (`/health`, `/api/ai/chat`, `/api/ai/sync`, background periodic RAG sync).
- `agent`: one shopping agent, its state, Context Engineering Level 1 sliding window (`max_history_messages`), and runtime loop (`AgentLoop.run` -> `LoopResult`).
- `business`: shopping capabilities; no LLM or framework dependency.
- `tools`: 7 typed actions exposed to the agent (`search_products`, `search_knowledge`, `get_product_detail`, `list_active_promotions`, `get_cart_summary`, `prepare_add_to_cart`, `get_order_status`), with zero upward dependency on `bootstrap.py`.
- `rag`: the only knowledge-retrieval seam; includes catalog sync (`scope="products"`), curated fresh-context platform knowledge (`rag/platform.py`, `scope="platform"`), in-memory index, and `QdrantIndex` (`rag/qdrant.py`, collection `cosmetic_knowledge`).
- `adapters`: LLM (`LLMAdapter`, `LangChainOpenAIAdapter`) and backend HTTP API integration (`BackendCatalogAdapter`).
- `conversation`: persistence (`PostgresConversationStore` sharing the primary `cosmetic_shop` database via `ai_messages`, plus `SqliteConversationStore` and `InMemoryConversationStore`).
- `guardrails`: prompt-injection blocking and output secret redaction (`GuardrailPolicy`).
- `evaluation`: golden Vietnamese dataset (`dataset.json`), `run_evaluation()`, and live benchmark (`benchmark.py`).

## Dependency rule

```text
bootstrap -> app / agent / tools / rag / adapters / conversation / guardrails
app -> agent -> tools -> business
                      -> adapters
agent -> tools -> rag
```

Business modules do not import FastAPI, LangChain, LangGraph, or a database client. Frameworks are replaceable implementations behind adapters.

The first RAG implementation is a deterministic lexical index so the pipeline
can be tested without a model provider. The production seam can later use
structured catalog filters plus semantic/vector retrieval.

The agent accesses commerce capabilities through `tools/`; tools delegate to
`business/` modules, and business modules receive adapters as dependencies.
The agent never imports a backend client directly.

Cart mutation is deliberately split into two stages: `CartTools` prepares a
typed pending action, and only a later explicit user confirmation may call the
backend cart mutation endpoint. The AI service does not bypass backend auth or
cart invariants.

The LLM provider is an adapter behind `LLMAdapter`. LangChain and LangGraph are
optional infrastructure implementations; business modules and tool contracts
remain usable without them. Install `pip install -e ".[agent]"` when the model
runtime is ready.

`agent/loop.py` documents the runtime contract explicitly: one decision-maker,
bounded tool steps, tool results appended to shared context, and a final answer.
LangGraph may replace this loop later when checkpointing/interrupt-resume is
needed; it does not introduce additional agents.

`ShoppingAgent` accepts an `LLMAdapter` by dependency injection. Without one,
the deterministic catalog path remains available for local development and
tests; with one, the same chat interface uses the bounded agent loop.

## Single-agent rule

There is one decision-maker: `ShoppingAgent`. Product search, comparison, routine recommendation, cart assistance, and RAG are tools/capabilities, not agents.

## Stop rule

This architecture is complete for the current business scope when the L3
criteria in [SYSTEM-DESIGN.md](SYSTEM-DESIGN.md) pass. Do not add an agent,
router tier, or workflow framework merely to increase technical complexity.

