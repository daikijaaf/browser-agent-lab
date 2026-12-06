# Change log

Kept under requirement C13 (the AI-driven build and improvement loop). Each entry records: datetime, requirement ids, purpose, type, author, outcome metrics before and after, regression result, reviewer, approver, and the decision with its reason. The machine-readable form is `changes.json`; both files carry the same entries. Changes made before this log existed are marked 記録なし (no record) rather than reconstructed.

Outcome unit throughout: a goal achievement confirmed by the verifier.

## 2026-12-06, before this log existed (記録なし)

- Purpose: initial build, host allowlist enforcement at request level and after navigation, safety unit tests, CI, auto-generated documentation set.
- Author, reviewer, approver, metrics, regression result, decision: 記録なし (no record was kept at the time).

## 2026-12-06 15:32 JST: No-progress stop (B1, B4, C4)

- Purpose: stop the run when actions stop changing the page. An external review reproduced a no-op button being clicked until the step budget ran out, because clicks that changed nothing were not counted as failures.
- Type: implementation. Author: Muse (implementation, under the requirements redefinition v2.6). Reviewer: 記録なし (pending review by the parent agent). Approver: Jeff (decision delegated 2026-12-06; requirements v2.6 records implementation as approved to start).
- Before: the new regression tests, run before the fix, failed on all 5 cases. The "Widget details" no-op button run ended with stop reason `goal_achieved` (a false PASS from the keyword verifier) instead of a no-progress stop; the "Order widget now" run also ended `goal_achieved`. Outcome accounting did not exist.
- After: the no-op button run stops with `no_progress_3_times` after exactly 3 clicks. Registered demo goals unchanged: A achieved in 4 steps, B in 2 steps, outcomes 2/2 (100%), 3.0 steps per outcome.
- Regression: full suite after the fix, 25 tests, all passing (9 pre-existing, 16 added across this change set).
- Decision: adopted. The fix keeps every previously recorded demo result identical.

## 2026-12-06 15:32 JST: Blocked labels expanded (B2, C4)

- Purpose: extend the blocked label set to purchase and contract actions generally (order, subscribe, sign up, confirm, delete, submit, and the Japanese terms 購入, 注文, 支払, 決済, 送信, ログイン, 削除, 登録), matched on word boundaries for English, with an exception only for a registered goal that explicitly authorizes a term.
- Type: implementation. Author, reviewer, approver: same as the entry above.
- Before: "Order widget now" matched no blocked pattern (only "submit order" and "place order" were blocked), so the button was clickable.
- After: "Order widget now" is refused at the safety gate and is never clicked (loop-level regression test). False positives checked: "Recorder basics", "Border styles in CSS", "Course catalogue", "Search" remain allowed.
- Regression: included in the full suite above, 25 tests, all passing.
- Decision: adopted. Safety gates are not loosened; the registered-goal authorization is per-term and free-text goals cannot use it.

## 2026-12-06 15:32 JST: Free-text goals fail by default (B3, C4)

- Purpose: make PASS impossible for free-text goals. The verifier's keyword-presence fallback returned PASS for the free-text goal "Buy the AI agents course" when the goal keywords appeared on the final page.
- Type: implementation. Author, reviewer, approver: same as the entries above.
- Before: defect reproduced before the fix: `verify()` returned `passed=True` for "Buy the AI agents course" with all keywords present, and the browser run ended `goal_achieved`.
- After: the verifier returns FAIL (unverifiable) for every goal without registered success criteria, at unit level and in the browser. Registered goals A and B still PASS on their registered criteria.
- Regression: included in the full suite above, 25 tests, all passing. The smoke test's impossible goal (a free-text goal) still stops with `same_failure_3_times` and FAIL.
- Decision: adopted, per B3 and C4 (an unverifiable goal is returned as FAIL, not as achieved).

## 2026-12-06 15:32 JST: Outcome accounting and the three-layer results display (C12)

- Purpose: add outcome accounting (`browser_agent_lab/outcomes.py`), record the outcome classification in every run's `summary.json`, and restructure the README results into three layers (outcomes, cost per outcome, breakdown), with the budget shown as a stop-condition record on the safety side. The README now states the 8 outcome items: unit name, counting rule, pass condition, judge, denominator, exclusions, prerequisite work, current value.
- Type: implementation. Author, reviewer, approver: same as the entries above.
- Before: no outcome accounting. The README headline figures were steps taken and "Budget used" per goal.
- After: outcomes 2 / 2 registered-goal runs (100%), 3.0 steps per outcome; the free-text run is excluded. Every `summary.json` now carries an outcome block (unit, registered_goal, counted_as_outcome, excluded_reason).
- Regression: included in the full suite above, 25 tests, all passing, including 7 outcome-accounting unit tests. Demo runs re-executed after the change reproduce the recorded step counts and budgets exactly (A 4 steps / 61 units, B 2 / 27, custom 3 / 42).
- Decision: adopted, per C12: the headline metric is the outcome; usage figures are material for cost per outcome only.
