# Dataset selection for the cosmetic shopping assistant

## Decision

The project does **not** use one public dataset as production truth. The
system is grounded in the project's own commerce catalog and uses public data
only for offline experiments:

| Layer | Selected source | Use | Must not be used for |
|---|---|---|---|
| Grounding | Current backend catalog | Product name, price, stock, promotion, policy | Training facts copied into the model |
| Search/ranking | Amazon Shopping Queries / ESCI | Query-product relevance, exact/substitute/complement/irrelevant ranking | Replacing the project's catalog IDs or prices |
| Beauty language | Amazon Reviews'23: `Beauty_and_Personal_Care` and `All_Beauty` | Review vocabulary, attribute extraction, sentiment/aspect experiments | Medical advice or production recommendations without catalog validation |
| Conversation and tool use | Project-owned synthetic + reviewed journeys | Intent, clarification, tool selection, confirmation, safety regression | Automatic retraining from raw user messages |
| Evaluation | `ai/evaluation/dataset.json` plus expanded reviewed cases | Release gate and regression testing | Measuring only text similarity |

## Why this is the correct type

The current product is an L3 bounded single-agent shopping assistant. Its
important behavior is tool selection and grounded answers, not general
conversation. Therefore the primary dataset type is a **task-oriented,
multi-turn, tool-grounded evaluation dataset**. Public product/review data is
secondary support for retrieval and language experiments.

## External references

- [Amazon Shopping Queries / ESCI repository](https://github.com/amazon-science/esci-data)
  provides query-product pairs and ESCI labels: Exact, Substitute,
  Complement, and Irrelevant. It is useful for ranking experiments, not for
  importing catalog truth.
- [Amazon Reviews'23](https://amazon-reviews-2023.github.io/) provides reviews,
  item metadata and links, including `Beauty_and_Personal_Care` and
  `All_Beauty` subsets. Use a small, license-reviewed subset only.

Before redistribution or training on an external subset, verify the dataset
terms and retain its attribution. Do not commit downloaded raw data to this
repository.

## First experiment

1. Freeze the current 15-case benchmark as `baseline-v0`.
2. Add 100--150 reviewed cases from the project's own catalog and tools.
3. Use ESCI only to measure query/product ranking quality on a mapped local
   catalog fixture.
4. Use Beauty reviews only for offline aspect/sentiment vocabulary; never let
   those records directly answer a customer.
5. Change one variable at a time: dataset/schema, tool descriptions, prompt,
   retrieval/ranking, then model/provider.

The first success gate is task success and groundedness, not model loss:
tool-selection accuracy, product recall@k, no-hallucination rate, safety
block rate, confirmation compliance, latency p50/p95, and user feedback.
