# Sample run summary

Real runs recorded on 2026-12-06 with Playwright (Chromium, headless) against the local demo site in `site/`. Ports are ephemeral, so the port number differs on every run.

| Goal | Steps | Stop reason | Budget used | Verifier |
| --- | --- | --- | --- | --- |
| A: Find the free AI agents course and open Unit 1 | 4 | goal_achieved | 61 of 200 units | PASS |
| B: Find the opening hours and closing day on the official information page | 2 | goal_achieved | 27 of 200 units | PASS |
| Custom: Find the quantum cooking masterclass and open Unit 9 | 3 | same_failure_3_times | 42 of 200 units | FAIL (expected: the page does not exist) |

Full per-run logs (`steps.jsonl`, `summary.json`, screenshots) are written under `runs/` on every run and are excluded from version control except for this file.
