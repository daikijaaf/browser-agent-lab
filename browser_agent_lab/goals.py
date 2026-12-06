"""Goal definitions.

A goal carries its own success criteria so the verifier module can check
the result independently of the agent that produced it.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Goal:
    name: str
    text: str
    start_path: str = "/index.html"
    # The verifier requires the final URL to match this pattern (regex
    # search) and every string in required_text to appear on the final page.
    success_url_pattern: str = ""
    required_text: tuple[str, ...] = field(default_factory=tuple)


GOALS: dict[str, Goal] = {
    "A": Goal(
        name="A",
        text="Find the free AI agents course and open Unit 1",
        success_url_pattern=r"/unit1\.html$",
        required_text=("Unit 1", "free AI Agents course"),
    ),
    "B": Goal(
        name="B",
        text="Find the opening hours and closing day on the official information page",
        success_url_pattern=r"/info\.html$",
        required_text=("Opening hours: 9:00 to 18:00", "Closed on Mondays"),
    ),
}


def goal_from_text(text: str) -> Goal:
    """Build an ad hoc goal from free text.

    Without registered success criteria the verifier can only check that
    the key words of the goal appear on the final page, which is a weak
    check. Registered goals A and B carry exact criteria.
    """
    return Goal(name="custom", text=text)
