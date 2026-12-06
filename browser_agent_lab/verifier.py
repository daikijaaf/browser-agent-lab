"""Independent goal verifier.

This module is deliberately separate from the agent and the planner. It
receives only the final URL and the final page text, and checks them
against the goal's success criteria. The agent never grades itself.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .goals import Goal
from .planner import goal_tokens


@dataclass
class Verdict:
    passed: bool
    details: list[str]


def verify(goal: Goal, final_url: str, final_text: str) -> Verdict:
    details: list[str] = []
    ok = True

    if goal.success_url_pattern:
        if re.search(goal.success_url_pattern, final_url):
            details.append(f"URL matches required pattern {goal.success_url_pattern}")
        else:
            ok = False
            details.append(
                f"URL {final_url} does not match required pattern {goal.success_url_pattern}"
            )
    if goal.required_text:
        for needle in goal.required_text:
            if needle in final_text:
                details.append(f"page contains required text: '{needle}'")
            else:
                ok = False
                details.append(f"page is missing required text: '{needle}'")
    if not goal.success_url_pattern and not goal.required_text:
        # Ad hoc goals: weak check, keyword presence only. Stated as such.
        tokens = goal_tokens(goal.text)
        present = [t for t in tokens if t in final_text.lower()]
        ok = len(present) == len(tokens) and bool(tokens)
        details.append(
            f"ad hoc goal, keyword check only: {len(present)}/{len(tokens)} goal keywords on final page"
        )

    return Verdict(passed=ok, details=details)
