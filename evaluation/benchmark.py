import argparse
from collections import defaultdict
import json
import math
import time
from urllib.request import Request, urlopen

from evaluation.scenarios import EvalResult, EvalScenario, evaluate_response, load_scenarios


def _percentile(sorted_values: list[float], pct: float) -> float:
    if not sorted_values:
        return 0.0
    idx = max(0, min(len(sorted_values) - 1, math.ceil(pct * len(sorted_values)) - 1))
    return sorted_values[idx]


def _call_chat(url: str, conversation_id: str, message: str, timeout: float) -> tuple[dict, float]:
    body = json.dumps({"conversation_id": conversation_id, "message": message}).encode("utf-8")
    req = Request(
        f"{url.rstrip('/')}/api/ai/chat",
        data=body,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    start = time.perf_counter()
    with urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return payload, elapsed_ms


def run_live_benchmark(url: str, scenarios: list[EvalScenario], timeout: float = 15.0) -> int:
    latencies: list[float] = []
    by_category: dict[str, list[EvalResult]] = defaultdict(list)
    tool_used_count = 0
    grounded_products_count = 0
    failures: list[tuple[EvalScenario, EvalResult]] = []

    for idx, scenario in enumerate(scenarios):
        payload, elapsed_ms = _call_chat(url, f"bench-{idx}", scenario.message, timeout)
        latencies.append(elapsed_ms)
        products = payload.get("products") or []
        tool_calls = payload.get("tool_calls") or []
        if tool_calls:
            tool_used_count += 1
        if products:
            grounded_products_count += 1

        res = evaluate_response(
            scenario,
            message=payload.get("message", ""),
            products=products,
            tool_calls=tool_calls,
        )
        by_category[scenario.category].append(res)
        if not res.passed:
            failures.append((scenario, res))

    total = len(scenarios)
    passed = total - len(failures)
    sorted_lat = sorted(latencies)
    avg_ms = sum(latencies) / total if total else 0.0
    p50_ms = _percentile(sorted_lat, 0.50)
    p95_ms = _percentile(sorted_lat, 0.95)

    print(f"=== Live AI Benchmark ({url}) ===")
    print(f"Total: {total} | Passed: {passed} | Pass Rate: {(passed / total * 100):.1f}%")
    print(f"Tool Invoked: {tool_used_count}/{total} | Grounded Products Returned: {grounded_products_count}/{total}")
    print(f"Latency (ms): avg={avg_ms:.1f} | p50={p50_ms:.1f} | p95={p95_ms:.1f}")
    print("\nPer-Category Breakdown:")
    for category, items in by_category.items():
        cat_pass = sum(1 for item in items if item.passed)
        print(f"  - {category:<16} {cat_pass}/{len(items)} ({cat_pass / len(items) * 100:.1f}%)")

    if failures:
        print("\nFailures:")
        for scenario, res in failures:
            print(f"  * [{scenario.category}] {scenario.name}: {res.detail}")
        return 1
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Run live AI evaluation benchmark.")
    parser.add_argument("--url", default="http://127.0.0.1:8001", help="Base URL of AI service")
    parser.add_argument("--dataset", default=None, help="Optional path to dataset.json")
    args = parser.parse_args()

    scenarios = load_scenarios(args.dataset)
    raise SystemExit(run_live_benchmark(args.url, scenarios))


if __name__ == "__main__":
    main()
