---
name: reproduce-first
description: Proof-first debugging. Reproduce the problem (a failing test, a failing command, or a measurement that ties the symptom to its cause) BEFORE proposing or applying any fix, or filing it as a bug. Use whenever the user reports a bug, error, crash, regression, incident, alert, cost spike, performance drop, or config or permission failure, asks "why is X broken / not working / wrong", or asks to "make sure about the fix" or "confirm the issue" before raising a ticket. Prevents fixing problems that don't exist and fixes aimed at the wrong cause.
trigger: /reproduce-first
---

# reproduce-first

> "Fixing a bug should automatically start with reproducing it." (*The Pragmatic Programmer*)

Skipping straight to a theory-based fix is the biggest cause of wasted debugging, and of "fixing" problems that don't exist. This skill enforces a proof-first workflow for code, infrastructure, cloud, data, cost and performance problems alike.

## Decision tree

```
Problem reported
  ├─ 0. What kind of problem is it? Classify before changing anything:
  │      (a) code does the wrong thing     → fix the code
  │      (b) stale/wrong expectation       → fix the TEST/assertion/belief, not the code (check history)
  │      (c) env/config/permission/infra   → fix the ENVIRONMENT, not the code
  │      (d) already fixed upstream        → reproduce on a clean, current version first
  │      (e) external dependency changed   → prove it is theirs, then report it to them
  ├─ 1. Can I run the failing scenario now?
  │      yes → reproduce (failing test > failing command), confirm the symptom matches
  │      no  → reproduce by measurement (below), climb the ladder as high as you can, SAY which rung
  ├─ 2. Choose a fix against the reproduction (at least two options when the fix is not obvious)
  └─ 3. Fix → 4. Re-run / re-measure (red → green, before → after)
```

## The rule

**No fix, and no bug report, without a reproduction, or an explicit statement of why you couldn't get one and at what confidence you proceed.** If you cannot reproduce at all, STOP, report, and ask. Never guess.

## Step 0: triage the premise

Classify the report before touching anything. Misclassifying (b), (c) or (e) as (a) is the classic "fixed a bug that didn't exist":

- **(a) Genuine code defect**: reproduce and fix the code.
- **(b) Stale or wrong expectation**: the system is correct; a test or someone's mental model encodes old behavior. Check the history of the lines first; fix the *expectation*.
- **(c) Environment, config, permission or infrastructure**: a missing variable, a policy that denies an action, a quota, a limit, a timeout, a stale deploy. The code may be fine; fix the environment, don't patch code to paper over it.
- **(d) Already fixed**: reproduce on a clean current version; it may only exist on a stale branch or an old deploy.
- **(e) External dependency changed**: a provider, partner, API or upstream service behaves differently. Prove the change is on their side with your own evidence before asking them.

**The user's theory is a hypothesis too.** When the report comes with a cause or a fix in mind ("it needs parallel workers", "it's the new release"), write it down and let the reproduction confirm or refute it before designing anything around it.

## Reproducing by measurement

When nothing can be rerun (production-only, an incident that already passed, a cost or performance trend), the reproduction is a measurement:

1. **State the symptom as a number with a window**: what changed, by how much, since when.
2. **Name the suspect cause and the nearest competing explanation.**
3. **Run the one observation that separates them**: logs, metrics, traces, a query log, billing or usage data, a policy or permission simulator, a before/after comparison around a change.
4. **Tie the symptom to the cause in time and size.** The cause must start when the symptom starts and account for most of it. A cause that explains 10% of a spike is not the cause.

Prefer read-only checks. If a sub-agent does the measuring, brief it to refute the hypothesis, not to confirm it, and to report the rung it reached.

## Reproduction confidence ladder

Climb as high as you can and state the rung you reached. Never present a lower rung as a confirmed proof.

1. **Full repro**: a test or command that fails for the reported reason on the current version. (gold)
2. **Proxy repro**: the full scenario can't run, so you exercise the suspect unit directly, simulate it (a dry run, a policy simulator, a replay), or measure it in the real environment as above. (good, label it "proxy")
3. **Static trace**: you point to the precise line or setting that produces the symptom but ran nothing. (weak, only for mechanically obvious faults, and say so)
4. **None**: STOP, report, ask.

A fix justified by rung 2 or 3 MUST be re-verified once it reaches the real environment. Say so explicitly, and leave a follow-up check if the proof only arrives later (the next scheduled run, the next billing day, real traffic).

**When a check is blocked** (no access, no permission, a gate needing approval), say which rung you stopped at and what the blocked check would settle, so the person can run it or grant it.

## Workflow

1. **Understand**: read the report literally, including any attachments or screenshots. Observed vs expected. Unclear? Ask one question, don't assume.
2. **Triage**: Step 0, classify (a) to (e), and write down any theory that came with the report.
3. **Reproduce**: on the current version, before changing anything. Climb the ladder. Confirm the failure matches the *reported reason* (a missing-import failure is not a logic-bug repro).
4. **Choose the fix**: when the fix is not obvious, offer at least two options and judge each by whether it removes the cause the reproduction found, not the symptom. Recommend one.
5. **Fix**: only now. Scope strictly to what the reproduction demands; no drive-by refactors. Fix whatever Step 0 identified (code, expectation, environment, or a report to the external party).
6. **Prove**: re-run the reproduction (must pass) or re-measure (the number must move), plus surrounding tests for regressions. On rung 2 or 3, state what final confirmation still needs.
7. **Keep the test**: a failing-then-passing test is a regression test; leave it in place.

**Filing instead of fixing**: when the outcome is a ticket rather than a fix, reproduce first all the same, and put the reproduction (command, query or measurement, and its result) in the ticket so whoever picks it up starts from proof.

## When the rule bends

- **Obvious one-line errors** on reading (wrong variable, off-by-one, a typo in a setting): rung 3 may substitute, say so.
- **User says "just apply this fix"**: follow it, note you skipped reproduction.
- **A live incident still causing harm**: mitigate first (roll back, disable, scale), then reproduce before the permanent fix.

## Anti-patterns this prevents

- Theory → edit → "done" without ever running or measuring the broken scenario.
- "Added a null check that should fix it" when nulls were never involved.
- Designing a fix around the reporter's theory before checking it.
- Patching application code to satisfy a test that asserts behavior the code intentionally no longer has.
- Patching code to paper over a config, permission or infrastructure failure.
- Blaming your own last change for what an external dependency changed, or the reverse.
- Presenting a static read or a simulation as a confirmed reproduction.
- Filing a bug nobody reproduced.
- Fixing something already fixed upstream, or only broken on a stale branch or deploy.
- Refactoring nearby code under the banner of a bug fix.

## References

- *The Pragmatic Programmer*, Hunt & Thomas: ["The best way to start fixing a bug is to make it reproducible…"](https://flylib.com/books/en/1.315.1.36/1/)
- *Debug It!*, Paul Butcher: the reproduce → diagnose → fix → reflect loop.
- [Regression testing](https://en.wikipedia.org/wiki/Regression_testing): record a test that exposes a fixed bug and re-run it.
