# AI lifecycle

## Process lifecycle

```text
validate config
  -> initialize LLM/backend/RAG adapters
  -> create agent runtime
  -> serve /api/ai/chat
  -> graceful shutdown
```

## Agent-run lifecycle

```text
receive request
  -> validate session and input
  -> load conversation/page/cart context
  -> agent decides
  -> execute a tool or answer
  -> validate tool result
  -> decide again when needed
  -> guardrail and output validation
  -> persist trace/message
  -> respond
```

Conversation history is loaded and appended by a `ConversationStore`. The
`InMemoryConversationStore` is used by isolated tests; `SqliteConversationStore`
provides durable local persistence. A production deployment can replace it with
a PostgreSQL adapter without changing the agent.

Any cart mutation must create a pending action and require explicit user confirmation before the backend is called.

## Knowledge lifecycle

```text
source/crawl
  -> raw document
  -> normalize
  -> validate
  -> chunk/embed/index
  -> versioned knowledge projection
  -> retrieve during agent runs
```

RAG is read-only during a chat run. It must not be used as the source of truth for live price, inventory, cart, order, or payment state.

The catalog sync is a separate worker operation. It fetches a version of the
backend catalog, builds a knowledge projection, and atomically replaces the
retrieval index. Chat requests never crawl or re-index synchronously.

