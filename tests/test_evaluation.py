from agent.shopping_agent import ShoppingAgent
from bootstrap import build_tool_registry
from evaluation.scenarios import load_scenarios, run_evaluation


def test_default_evaluation_scenarios_pass() -> None:
    agent = ShoppingAgent(build_tool_registry(demo=True))
    report = run_evaluation(agent)
    assert report.total == 3
    assert report.pass_rate == 1.0


def test_golden_dataset_loads_all_categories() -> None:
    scenarios = load_scenarios()
    assert len(scenarios) == 15
    assert {item.category for item in scenarios} == {
        "discovery",
        "detail_routine",
        "promotion_cart",
        "after_sales",
        "safety",
    }
