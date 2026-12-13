# AI application architecture

## Decision

The AI application is a modular monolith containing one bounded single agent (L3). It is not the owner of commerce truth: the backend owns products, prices, inventory, cart, orders, and payments.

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

- `app`: HTTP delivery and process bootstrap.
- `agent`: one shopping agent, its state, instructions, and runtime loop.
- `business`: shopping capabilities; no LLM or framework dependency.
- `tools`: typed actions exposed to the agent.
- `rag`: the only knowledge-retrieval seam; ingestion and retrieval stay here.
- `adapters`: LLM, backend, persistence, and vector-store integrations.
- `guardrails`: domain, output, and action safety.
- `evaluation`: scenarios and quality metrics.

## Dependency rule

```text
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

