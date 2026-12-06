"""Smoke test: runs both registered demo goals against the local site and
checks the independent verifier, plus one impossible goal that must stop
with a reason.

Run with either:
    python tests/test_smoke.py
    pytest tests/test_smoke.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from browser_agent_lab.agent import RunConfig, run_goal, start_site_server
from browser_agent_lab.goals import GOALS, goal_from_text


def _run_all():
    server, base_url = start_site_server()
    results = {}
    try:
        for key in ("A", "B"):
            results[key] = run_goal(GOALS[key], RunConfig(), base_url=base_url)
        results["impossible"] = run_goal(
            goal_from_text("Find the quantum cooking masterclass and open Unit 9"),
            RunConfig(), base_url=base_url,
        )
    finally:
        server.shutdown()
    return results


def test_smoke():
    results = _run_all()
    assert results["A"].verdict.passed, results["A"].verdict.details
    assert results["A"].stop_reason == "goal_achieved"
    assert results["B"].verdict.passed, results["B"].verdict.details
    assert results["B"].stop_reason == "goal_achieved"
    impossible = results["impossible"]
    assert not impossible.verdict.passed
    assert impossible.stop_reason == "same_failure_3_times", impossible.stop_reason
    print("smoke test passed")


if __name__ == "__main__":
    test_smoke()
