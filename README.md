# browser-agent-lab

A small browser agent in Python that navigates a website toward a stated goal, with explicit stopping conditions, safety gates, and a verifier that is independent of the agent. It runs with no API key: the decision step is a transparent rule-based planner, and the demo runs entirely against a local static site, so it is reproducible offline.

Built with Playwright (real Chromium, headless by default).

## Why this project

This is one of three small projects about building environments where
AI systems do careful work: safe delegation (this repository),
deliberation (multi-agent-langgraph-lab), and grounded knowledge
(rag-eval-lab).

The design reflects a delegation style: an agent may act on its own
inside clear limits, it must stop at defined gates (purchases, sending,
credentials), every stop has a recorded reason, and the result is
checked by a verifier that is not the agent itself. Autonomy is set by
the stop rules, not by trust.

## How it works

```
goal text
   |
   v
observe  -> extract visible text and interactive elements (tags, labels, links)
   |
   v
plan     -> RuleBasedPlanner scores each element label against the goal keywords
   |        and returns one Action (click, fill the search box, or none),
   |        with the reason recorded
   v
safety   -> blocked label, credential field, and host allowlist checks
   |
   v
act      -> click or type in the real browser, one screenshot per step
   |
   v
verify   -> the verifier module (separate code) checks the page against the
            goal's success criteria; the planner never sees the verdict
   |
   +---- repeat until a stopping condition fires
```

### Where an LLM planner would slot in

The loop talks to the planner only through the `Planner` interface in `browser_agent_lab/planner.py`: it receives an `Observation` (URL, title, page text, elements) and returns an `Action`. An LLM planner implements the same method, for example by sending the observation to a model and parsing one action back. Nothing else changes: stopping conditions, safety gates, logging, and the verifier stay exactly as they are, which is the point of keeping the planner behind an interface.

## Stopping conditions

Every run ends with one of these reasons, written to the log and to `summary.json`:

| Stop reason | Meaning |
| --- | --- |
| `goal_achieved` | The verifier confirmed the goal's success criteria on the current page |
| `max_steps` | The step limit was reached (default 20, `--max-steps`) |
| `same_failure_3_times` | The same failure (no matching element, or a failed action) occurred 3 times |
| `page_load_failed` | The start page could not be loaded |
| `budget_exceeded` | The step budget ran out. Each observe and act cycle costs 10 units plus 1 unit per interactive element on the page. Default cap 200, set with `--budget`. This is a token-equivalent budget: it stands in for the input cost an LLM planner would incur per cycle |
| `safety_gate` | A safety gate refused the action (see below) |

## Safety gates

- The agent refuses to click elements whose label matches purchase, payment, checkout, order submission, sending, or login patterns, and refuses to type into password or credential fields. The demo course page contains a "Buy this course" button, which the planner never selects for the demo goals and the gate would refuse in any case.
- Navigation is limited to an allowlist of hosts (localhost for the demo), enforced at three points:
  - Before a click: a link whose href leaves the allowlist is refused and stops the run with `safety_gate`.
  - At request level: every request the page makes is intercepted (`page.route`), and a request to a host outside the allowlist is aborted before it leaves the browser.
  - After navigation: the landed URL is checked again, because the pre-click href check cannot see redirects or script driven navigation. A landing outside the allowlist stops the run with `safety_gate`, and the landed URL is written to the log.
- A run that hits a gate stops and reports it. It does not try to route around the gate.
- The three refusals (purchase label, password field, non-allowlisted host) are covered by unit tests in `tests/test_safety.py`, which run without a browser. The browser runs themselves are covered by `tests/test_smoke.py`.

## The demo site

`site/` is a small fictional training-course site (Northwind Learning): a home page, a course catalogue with a working search box, course pages with units, and an official information page with opening hours. The agent serves it on a local ephemeral port at the start of each run. No external service is contacted.

## How to run

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m playwright install chromium

.venv/bin/python -m browser_agent_lab run --goal A
.venv/bin/python -m browser_agent_lab run --goal B
.venv/bin/python -m browser_agent_lab run --goal "Find the quantum cooking masterclass and open Unit 9"
.venv/bin/python tests/test_smoke.py
.venv/bin/python -m unittest discover -s tests
```

- Goal A: "Find the free AI agents course and open Unit 1"
- Goal B: "Find the opening hours and closing day on the official information page"
- A free-text goal can be passed to `--goal`. Ad hoc goals have no registered success criteria, so the verifier falls back to a keyword presence check and says so in its output.
- Options: `--budget N`, `--max-steps N`, `--headed` to show the browser.
- Exit code is 0 when the verifier passes and 1 when it does not.
- Each run writes `steps.jsonl`, `summary.json`, and one screenshot per step under `runs/<timestamp>-goal-<name>/`.

## Real results

Recorded on 2026-12-06 against the local demo site. The smoke test (`tests/test_smoke.py`) reproduces all three runs and passed. The three runs were repeated after the allowlist enforcement was extended (request interception and the post-navigation check, 2026-12-06) and produced identical step counts, budgets, and verdicts.

| Goal | Steps taken | Path | Stop reason | Budget used | Verifier |
| --- | --- | --- | --- | --- | --- |
| A | 4 | Home, Course catalogue, AI Agents Fundamentals, Unit 1 | goal_achieved | 61 of 200 | PASS: final URL matches `/unit1.html`, page contains "Unit 1" and "free AI Agents course" |
| B | 2 | Home, Official information | goal_achieved | 27 of 200 | PASS: final URL matches `/info.html`, page contains "Opening hours: 9:00 to 18:00" and "Closed on Mondays" |
| Impossible goal (quantum cooking masterclass, Unit 9) | 3 | Stayed on Home | same_failure_3_times | 42 of 200 | FAIL, as expected: no element on any page matched the goal, and the agent stopped with a reason instead of looping |

See `runs/sample-summary.md` for the same results in summary form.

## Sample output

The full artifacts of the three runs above, recorded on 2026-12-06,
are staged in `sample-output/`: the step-by-step logs
(`steps.jsonl`), the run summaries (`summary.json`), and the
screenshot taken at every step.

- [sample-output/INDEX.md](sample-output/INDEX.md): what was run, and
  what each file is.
- `sample-output/goal-a/`: goal A, passed in 4 steps.
- `sample-output/goal-b/`: goal B, passed in 2 steps.
- `sample-output/goal-impossible/`: the impossible goal, stopped
  after 3 identical failures with the reason recorded.

## Project structure

```
browser-agent-lab/
  browser_agent_lab/
    __main__.py      CLI entry point
    agent.py         the loop, local site server, logging, screenshots
    planner.py       Planner interface and the rule-based planner
    safety.py        blocked label patterns, credential fields, host allowlist
    verifier.py      independent goal verifier
    goals.py         registered goals with their success criteria
  site/              the local demo site (8 HTML pages)
  tests/
    test_smoke.py    runs goals A, B, and the impossible goal; asserts the verdicts
    test_safety.py   unit tests for the safety gates: purchase label, password field, host allowlist
  runs/              per-run logs and screenshots (excluded from git, except sample-summary.md)
  generate_docs.py   generates the documentation set below (stdlib only)
  docs/generated/    BRD.md, PRD.md, SDD.md, TSD.md, TRACEABILITY.md (auto-generated, do not edit)
  requirements.txt
  LICENSE
```

## Documentation (auto-generated)

This project generates its own documentation set; it is not maintained
by hand. `generate_docs.py` (standard library only, no Playwright
needed) reads the codebase — the registered goals, the safety patterns,
the `RunConfig` defaults, the site inventory, and the real test
inventory — and writes five documents to `docs/generated/`:

- `BRD.md`: business objectives (BO-1 to BO-5)
- `PRD.md`: functional and non-functional requirements (FR-01 to FR-20, NFR-1 to NFR-5), with the recorded results
- `SDD.md`: modules M1 to M8 mapped to the real files, and the design decisions behind them
- `TSD.md`: the safety-gate unit tests, the browser smoke test, and the coverage gaps
- `TRACEABILITY.md`: the BO → FR → Module → Test matrix, with honest gaps where a requirement has no dedicated test

Regenerate it in any of three ways: `python generate_docs.py`,
`python -m browser_agent_lab docs`, or simply run a goal — the set is
regenerated automatically after every run completes, and a
documentation failure never breaks the run or changes its exit code.
Do not edit the generated files by hand; edit `generate_docs.py`.

## Limitations

- The rule-based planner only follows keyword overlap between the goal and element labels. It cannot handle goals that require reading comprehension, pages whose labels do not resemble the goal wording, or multi-field forms.
- Observation uses visible text and DOM elements. Canvas-rendered or heavily scripted pages may expose little to observe.
- The budget is a proxy measured in units per cycle, not a real token count. It becomes a real token budget when an LLM planner is attached.
- Ad hoc goals get a weak verifier check (keyword presence). Only registered goals carry exact success criteria.
- The demo is localhost only by design. The allowlist is configurable in `RunConfig`, but widening it is a deliberate decision, not a default.

## Next steps

- Implement an LLM planner behind the existing `Planner` interface and compare it with the rule-based planner on the same goals and the same verifier.
- Add a human approval gate before any action on real sites: the agent proposes, a person confirms, then it acts.
- Extend the verifier with per-goal page state checks (for example, a specific element being present), not only URL and text.
- Record token usage per cycle once an LLM planner is attached, and charge it against the existing budget mechanism.

## License

MIT. See `LICENSE`.
