---
name: reproduce-first
description: Debugging discipline — reproduce the reported bug (ideally as a failing test) BEFORE proposing or applying any fix. Use whenever the user reports a bug, unexpected behavior, error, crash, regression, or asks "why is X broken / not working / wrong". Prevents fixing problems that don't actually exist.
trigger: /reproduce-first
---

# reproduce-first

> "Fixing a bug should automatically start with reproducing it." — *The Pragmatic Programmer*

Skipping straight to a theory-based fix is the biggest cause of wasted debugging — and of "fixing" bugs that don't exist. This skill enforces a proof-first workflow.

## Decision tree

```
Bug reported
  ├─ 0. Is this even a code defect? Classify before editing:
  │      (a) code does wrong thing      → fix the code
  │      (b) stale/wrong expectation    → fix the TEST/assertion, not the code  (check git log/blame)
  │      (c) env/config/setup/restart   → fix the ENVIRONMENT, not the code
  │      (d) already fixed on main       → reproduce on clean checkout first
  ├─ 1. Can I run the failing scenario now?
  │      yes → reproduce (failing test > failing command), confirm symptom matches
  │      no  → climb the confidence ladder to the highest rung you can, and SAY which rung
  └─ 2. Fix → 3. Re-run / re-verify (red → green)
```

## The rule

**No fix without a reproduction — or an explicit statement of why you couldn't get one and at what confidence you proceed.** If you cannot reproduce at all, STOP, report, and ask. Never guess.

## Step 0 — Triage the premise (is it a bug?)

Classify the report before touching code. Misclassifying (b) or (c) as (a) is the classic "fixed a bug that didn't exist":

- **(a) Genuine code defect** — reproduce and fix the code.
- **(b) Stale / wrong expectation** — the code is correct; a test or the user's mental model encodes old/removed behavior (e.g. a test asserting a hard-coded response a recent commit intentionally removed). Run `git log`/`blame` on the lines first; fix the *expectation*.
- **(c) Environment / config / setup** — missing env var, unbuilt deps, stale dev server needing restart, unconfigured credentials. The code may be fine; fix the environment, don't patch code to paper over it.
- **(d) Already fixed** — reproduce on a clean current checkout; may only exist on the user's stale branch.

## Reproduction confidence ladder

Climb as high as you can; state the rung you reached. Never present a lower rung as a confirmed proof.

1. **Full repro** — a test/command that fails for the reported reason on current code. (gold)
2. **Proxy repro** — full scenario can't run (no DB, prod-only, needs restart): exercise the suspect unit directly, or trace the exact failing input by hand to the diverging line. (good — label "proxy")
3. **Static trace** — you point to the precise line producing the symptom but ran nothing. (weak; only for mechanically-obvious faults — say so)
4. **None** — STOP, report, ask.

A fix justified by rung 2 or 3 MUST be re-verified once the environment is available — say so explicitly.

## Workflow

1. **Understand** — read the report literally; observed vs expected. Unclear? Ask one question, don't assume.
2. **Triage** — Step 0: classify (a)/(b)/(c)/(d).
3. **Reproduce** — on current code, before changing anything; climb the ladder; confirm the failure matches the *reported reason* (a missing-import failure is not a logic-bug repro).
4. **Fix** — only now. Scope strictly to what the reproduction demands; no drive-by refactors. Fix whatever Step 0 identified (code, expectation, or environment).
5. **Prove** — re-run the reproduction (must pass) + surrounding tests for regressions. If you were on rung 2/3, state that final confirmation still needs the real environment.
6. **Keep the test** — a new failing-then-passing test is a regression test; leave it in place.

## When the rule bends

- **Obvious one-line errors** on reading (wrong variable, off-by-one): rung 3 may substitute — say so.
- **User says "just apply this fix"**: follow it, note you skipped reproduction.
- **Prod-only, no test layer**: rung 2 (logged command, curl, manual step).

## Anti-patterns this prevents

- Theory → edit → "done" without ever running the broken scenario.
- "Added a null check that should fix it" when nulls were never involved.
- Patching application code to satisfy a test that asserts behavior the code intentionally no longer has.
- Patching code to paper over a setup/env failure unrelated to the code.
- Presenting a static read as a confirmed reproduction.
- Fixing a bug already fixed on main, or only on the user's stale branch.
- Refactoring nearby code under the banner of a bug fix.

## References

- *The Pragmatic Programmer* — Hunt & Thomas: ["The best way to start fixing a bug is to make it reproducible…"](https://flylib.com/books/en/1.315.1.36/1/)
- *Debug It!* — Paul Butcher: the reproduce → diagnose → fix → reflect loop.
- [Regression testing](https://en.wikipedia.org/wiki/Regression_testing) — record a test that exposes a fixed bug and re-run it.
