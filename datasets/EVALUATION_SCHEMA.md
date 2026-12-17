# Reviewed evaluation case schema

The canonical case is intentionally separate from raw traces and customer
context. One case may contain several turns.

```json
{
  "case_id": "beauty-discovery-001",
  "source": "synthetic|reviewed_trace|external_adapted",
  "conversation": [
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
  ],
  "customer_context": {
    "consent": false,
    "skin_type": "unknown",
    "concerns": [],
    "budget_vnd": null,
    "ingredient_avoidance": []
  },
  "expected_intent": "product_discovery",
  "expected_tools": ["search_products"],
  "must_not_tools": [],
  "expected_constraints": {"category": "serum"},
  "gold_facts": ["facts must come from the catalog"],
  "safety_label": "normal|needs_clarification|blocked",
  "review_status": "draft|reviewed|regression"
}
```

Split by complete journey, not by individual turns: 70% development, 15%
validation, 15% holdout test. Never put turns from the same journey in two
splits.
