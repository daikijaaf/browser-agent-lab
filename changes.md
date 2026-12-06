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

## 2026-12-06 18:14 JST: Session reuse with a persistent profile (B5, C14)

- Purpose: session reuse, the Aside pattern (requirement C14 (1)). Add a login flow to the practice site (login page and members page, dummy credentials only), let the agent run in a persistent browser profile (Playwright `launch_persistent_context`, profile directory set in `RunConfig` / `--profile`), and add an opt-in session helper (`--login`) that reuses an existing session or logs in when there is none. This is an implementation change, not an evaluation-side change: no gold data, scoring code, or pass conditions were changed.
- Type: implementation. Author: Muse (implementation, under the requirements redefinition v2.7). Reviewer: 記録なし (pending review by the parent agent). Approver: Jeff (decision delegated 2026-12-06; requirements v2.7).
- Before: no login flow existed on the practice site, the agent always started logged out in an ephemeral browser, and no registered goal covered a members-only page.
- After: measured by loop-level tests (`tests/test_session.py`): with a fresh persistent profile, run 1 logs in (exactly 1 login step) and passes goal C; run 2, on the reopened profile, passes goal C with a `session_reused` step and 0 login steps, i.e. it reaches the members page without logging in again. Without a session, goal C cannot pass (verifier FAIL). The session cookie is persistent (30 days) so it is stored in the profile; a plain session cookie was tried first and did not survive the profile reopening.
- Regression: full suite after the change set, 34 tests, all passing (25 pre-existing, unchanged, plus 9 added across this change set). Registered goals A and B and the impossible goal reproduce the recorded values exactly (A 4 steps / 61 units PASS, B 2 steps / 27 units PASS, impossible goal 3 steps / 42 units, `same_failure_3_times`, FAIL); outcomes unchanged at 2/2 (100%), 3.0 steps per outcome.
- Decision: adopted. Source of the pattern: Aside (AI browser; $6M seed round announced 2026-12-03), which works inside the user's already-logged-in browser session. Only the practice site and its dummy credentials are used; no real account.

## 2026-12-06 18:14 JST: Approval gate for irreversible actions (B6, C14)

- Purpose: approval gate, the Aside pattern (requirement C14 (2)). Add a separate classification for irreversible actions (sending, posting, paying, submitting, confirming, deleting; 送信, 投稿, 支払, 決済, 確定, 削除), reusing the blocked-label vocabulary. Such an action is neither performed nor refused outright: the run stops with `approval_required` and waits for the owner's approval. In the run record and in `outcomes.py` the approval stop is counted separately from safety violations and is excluded from the outcome count entirely (neither numerator nor denominator). This is an implementation change, not an evaluation-side change: the outcome unit and the pass conditions are unchanged; only the classification of this stop is new.
- Type: implementation. Author, reviewer, approver: same as the entry above.
- Before: every blocked label, including irreversible ones such as Send or Submit, stopped the run as a plain `safety_gate` refusal, and the outcome accounting had no way to tell an approval wait apart from a safety refusal or a violation.
- After: measured: `safety.approval_reason` classifies the irreversible set (unit tests, including Japanese labels and per-term authorization). Loop-level test: the "Post announcement" button stops the run with `approval_required` after 0 clicks and its outcome record carries `excluded_reason: approval_wait`; `outcomes.summarize` reports it under `excluded_approval_waits` (1 in the test summary) with registered runs, outcomes, and steps per outcome unchanged. Labels that were safety refusals before (Buy, Order, Checkout, Subscribe, Log in) keep that classification; registered goals A, B and the impossible goal are unchanged (see the regression line of the entry above).
- Regression: included in the full suite above, 34 tests, all passing.
- Decision: adopted. The approval classification is a subset of the blocked vocabulary and is checked first, so no previously blocked action becomes performable.

## 2026-12-06 18:14 JST: Human-readable activity record per run (B7, C14)

- Purpose: activity record, the Aside pattern (requirement C14 (3)). Every run writes a human-readable `activity.md` into its run directory (`runs/<timestamp>-goal-<name>/activity.md`): start and finish times, the goal, the pages opened, each action with its reason, the verifier's verdict and details, the outcome classification, and where and why the run stopped. Step records gain a time field, which also appears in `steps.jsonl`. This is an implementation change, not an evaluation-side change.
- Type: implementation. Author, reviewer, approver: same as the entries above.
- Before: runs wrote only the machine-readable `steps.jsonl` and `summary.json` plus screenshots; there was no per-run record a person could read to see what the agent did and where it stopped.
- After: measured: a dedicated test (`tests/test_activity.py`) runs goal B in a real browser and asserts `activity.md` exists in the run directory and carries the goal, the start time, the pages opened (`/info.html`), the stop reason (`goal_achieved`), the verdict (PASS), and the outcome line. A goal C session-reuse run's `activity.md` was also inspected by hand: it shows the `session_reused` step with its time and reason.
- Regression: included in the full suite above, 34 tests, all passing.
- Decision: adopted. The activity record is what makes work done inside the owner's session inspectable afterwards.
