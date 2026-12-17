# AI data collection and evaluation datasets

## Purpose

This directory contains **synthetic or anonymized** data for testing the
current single-agent shopping assistant. It is not a dump of production user
data.

## Canonical data layers

```text
Customer Context (opt-in)
  -> Conversation Trace (operational)
  -> Feedback (user rating)
  -> Curated Evaluation Case (anonymized/synthetic)
```

### Customer Context

Only collect fields the customer intentionally provides during a shopping
conversation or explicitly saves as a preference:

- `skin_type`: `oily | dry | combination | normal | sensitive | unknown`
- `concerns`: controlled list such as `acne`, `dehydration`, `dark_spots`
- `budget_vnd`: optional numeric range
- `ingredient_avoidance`: optional user-provided preference
- `routine_level`: `beginner | intermediate | advanced`
- `consent`: required before persistent storage

Do not collect diagnoses, medical history, identity documents, passwords,
payment data, or raw authentication tokens in AI datasets.

### Conversation Trace

Operational data used to debug and evaluate:

- anonymized `conversation_id`;
- user message;
- selected tool names and statuses;
- returned product IDs, not copied product secrets;
- latency and error class;
- final answer;
- timestamp.

Apply retention and deletion policy before exporting traces into evaluation.

### Feedback

The runtime endpoint `POST /api/ai/feedback` stores a rating of `1` or `-1`
and an optional comment. Feedback is a signal for review, not an automatic
instruction to retrain or change production behavior.

## Dataset rules

1. Keep production traces separate from committed fixtures.
2. Replace identity with stable synthetic IDs before evaluation.
3. Keep expected behavior and safety labels explicit.
4. Never use a user message as a golden answer without human review.
5. Add failed cases to the regression set only after removing secrets and PII.

## Files

- `user_profiles.synthetic.jsonl`: opt-in beauty contexts for personalization tests.
- `journeys.synthetic.jsonl`: multi-turn shopping journeys and expected tools.
- `feedback_cases.synthetic.jsonl`: reviewed positive/negative examples.
- `EXTERNAL_SOURCES.md`: selected public sources and their allowed experiment
  boundaries.
- `EVALUATION_SCHEMA.md`: canonical reviewed multi-turn evaluation schema.

The release benchmark must include unknown-product, missing-fact, medical and
prompt-injection cases. A response is not considered grounded merely because
it is fluent: expected tools, expected facts and forbidden tools must also be
checked.

Run the offline evaluation from `ai/`:

```powershell
python -m pytest -q
```
