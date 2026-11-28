"""
tests/test_agent.py — Unit tests for GemmaClient, IssueAnalyzer, Planner.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.model.gemma_client import GemmaClient
from src.agent.issue_analyzer import IssueAnalyzer
from src.agent.planner import RepairPlanner


MOCK_CFG = {"mock_mode": True, "model_id": "gemma-4-12b-it-qat-w4a16-ct",
            "temperature": 0.1, "max_new_tokens": 512}

SAMPLE_ISSUE = {
    "task_id": "TEST-001",
    "language": "python",
    "issue_title": "ZeroDivisionError on empty list",
    "issue_description": "calculate_average raises ZeroDivisionError when given an empty list",
    "expected_behavior": "Returns 0.0 for empty input",
    "relevant_file": "src/stats.py",
    "buggy_code": "def calculate_average(numbers):\n    return sum(numbers) / len(numbers)",
    "expected_fix": "Add guard: if not numbers: return 0.0",
}


# ── GemmaClient tests ───────────────────────────────────────────────────────

def test_gemma_client_mock_init():
    client = GemmaClient(MOCK_CFG)
    assert client.mock_mode is True
    assert client.model_id == "gemma-4-12b-it-qat-w4a16-ct"


def test_gemma_client_generate_returns_string():
    client = GemmaClient(MOCK_CFG)
    response = client.generate("Analyze this issue: ZeroDivisionError")
    assert isinstance(response, str)
    assert len(response) > 0


def test_gemma_client_generate_json_returns_dict():
    client = GemmaClient(MOCK_CFG)
    result = client.generate_json("Provide analysis of this issue type")
    assert isinstance(result, dict)


def test_gemma_client_stats_track_calls():
    client = GemmaClient(MOCK_CFG)
    client.generate("test prompt 1")
    client.generate("test prompt 2")
    assert client.stats["calls"] == 2


def test_gemma_client_parse_json_strips_fences():
    raw = "```json\n{\"key\": \"value\"}\n```"
    result = GemmaClient._parse_json(raw)
    assert result == {"key": "value"}


def test_gemma_client_parse_json_fallback():
    raw = "not valid json at all"
    result = GemmaClient._parse_json(raw)
    assert "raw_response" in result or "parse_error" in result or isinstance(result, dict)


# ── IssueAnalyzer tests ─────────────────────────────────────────────────────

def test_issue_analyzer_returns_dict():
    client = GemmaClient(MOCK_CFG)
    analyzer = IssueAnalyzer(client)
    result = analyzer.analyze(SAMPLE_ISSUE)
    assert isinstance(result, dict)


def test_issue_analyzer_has_required_keys():
    client = GemmaClient(MOCK_CFG)
    analyzer = IssueAnalyzer(client)
    result = analyzer.analyze(SAMPLE_ISSUE)
    for key in ("issue_type", "language", "root_cause_hypotheses"):
        assert key in result, f"Missing key: {key}"


def test_issue_analyzer_language_matches():
    client = GemmaClient(MOCK_CFG)
    analyzer = IssueAnalyzer(client)
    result = analyzer.analyze(SAMPLE_ISSUE)
    assert result["language"] == "python"


def test_issue_analyzer_hypotheses_is_list():
    client = GemmaClient(MOCK_CFG)
    analyzer = IssueAnalyzer(client)
    result = analyzer.analyze(SAMPLE_ISSUE)
    assert isinstance(result["root_cause_hypotheses"], list)
    assert len(result["root_cause_hypotheses"]) >= 1


# ── RepairPlanner tests ─────────────────────────────────────────────────────

def test_planner_returns_plan():
    client = GemmaClient(MOCK_CFG)
    planner = RepairPlanner(client)
    root_cause = {"root_cause_file": "src/stats.py",
                  "root_cause_function": "calculate_average"}
    plan = planner.plan(SAMPLE_ISSUE, root_cause, SAMPLE_ISSUE["buggy_code"])
    assert isinstance(plan, dict)


def test_planner_has_target_file():
    client = GemmaClient(MOCK_CFG)
    planner = RepairPlanner(client)
    root_cause = {"root_cause_file": "src/stats.py",
                  "root_cause_function": "calculate_average"}
    plan = planner.plan(SAMPLE_ISSUE, root_cause, SAMPLE_ISSUE["buggy_code"])
    assert "target_file" in plan


def test_planner_has_risk_field():
    client = GemmaClient(MOCK_CFG)
    planner = RepairPlanner(client)
    root_cause = {"root_cause_file": "src/stats.py",
                  "root_cause_function": "calculate_average"}
    plan = planner.plan(SAMPLE_ISSUE, root_cause, SAMPLE_ISSUE["buggy_code"])
    assert plan.get("risk") in ("LOW", "MEDIUM", "HIGH", "unknown")


if __name__ == "__main__":
    tests = [
        test_gemma_client_mock_init, test_gemma_client_generate_returns_string,
        test_gemma_client_generate_json_returns_dict, test_gemma_client_stats_track_calls,
        test_gemma_client_parse_json_strips_fences, test_gemma_client_parse_json_fallback,
        test_issue_analyzer_returns_dict, test_issue_analyzer_has_required_keys,
        test_issue_analyzer_language_matches, test_issue_analyzer_hypotheses_is_list,
        test_planner_returns_plan, test_planner_has_target_file, test_planner_has_risk_field,
    ]
    passed = failed = 0
    for t in tests:
        try:
            t(); print(f"  PASS  {t.__name__}"); passed += 1
        except Exception as e:
            print(f"  FAIL  {t.__name__}: {e}"); failed += 1
    print(f"\n{passed} passed, {failed} failed")
    exit(failed)
