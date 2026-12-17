# Responsibilities and Runbook

## AI module owns

- request validation and conversation context;
- agent decision loop and step limit;
- tool allowlist and tool result shaping;
- knowledge projection and retrieval;
- guardrails and safe fallback;
- AI trace/evaluation contracts.

## Commerce backend owns

- authentication and authorization;
- product, variant, price and inventory truth;
- cart, order, payment, shipping and return mutations;
- business invariants and transactional consistency.

## Frontend owns

- chat panel and user-visible loading/error states;
- rendering product cards and pending confirmation;
- forwarding authenticated session to the AI request;
- executing the explicit add-to-cart confirmation through the commerce API;
- presenting fallback/contact escalation.

## Operators own

- LLM/provider credentials;
- backend OAuth and database configuration;
- Qdrant availability and storage;
- alerting, logs, backups and secret rotation;
- evaluation threshold before release.

## Incident order

1. Check `/health` for AI, backend, database, Redis and Qdrant.
2. Check whether the failure is provider, backend, retrieval or frontend.
3. Disable LLM provider only if deterministic catalog fallback is safer.
4. Never repair live price/stock by editing the RAG projection.
5. Preserve the trace and add the failed request to evaluation before changing code.

## Required environment groups

### Commerce

`BACKEND_URL`, `DATABASE_URL`, backend OAuth configuration and Redis settings.

### AI provider

`AI_LLM_PROVIDER`, `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`.

### AI persistence/retrieval

`AI_DATABASE_URL` or `AI_STATE_DB`, `QDRANT_URL`, `QDRANT_COLLECTION`,
`AI_SYNC_INTERVAL_SECONDS`.

Secrets belong in an ignored environment file or secret manager, never in
source control or frontend bundles.
