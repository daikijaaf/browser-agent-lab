"""Command line entry point.

Examples:
    python -m browser_agent_lab run --goal A
    python -m browser_agent_lab run --goal B
    python -m browser_agent_lab run --goal "Find the free AI agents course and open Unit 1"
"""
from __future__ import annotations

import argparse
import sys

from .agent import RunConfig, run_goal
from .goals import GOALS, goal_from_text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="browser_agent_lab")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="run one goal against the local demo site")
    run.add_argument("--goal", required=True,
                     help="a registered goal key (A or B) or a free-text goal")
    run.add_argument("--max-steps", type=int, default=20)
    run.add_argument("--budget", type=int, default=200,
                     help="step budget in units; each observe and act cycle costs units")
    run.add_argument("--headed", action="store_true", help="show the browser window")
    args = parser.parse_args(argv)

    if args.command == "run":
        goal = GOALS[args.goal] if args.goal in GOALS else goal_from_text(args.goal)
        print(f"goal {goal.name}: {goal.text}")
        result = run_goal(
            goal,
            RunConfig(max_steps=args.max_steps, budget_units=args.budget,
                      headless=not args.headed),
        )
        return 0 if result.verdict.passed else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
