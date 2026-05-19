---
name: feature-delivery-workflow
description: Structured workflow for implementing or updating software features with explicit prompt reflection, acceptance criteria, TDD, realistic edge-case coverage, and incremental codebase improvement. Use when Codex is asked to add features, change behavior, refactor a scoped area, or fix bugs in a project and should follow a disciplined delivery process instead of jumping straight into code.
---

# Planning
Interview me relentlessly about every aspect of this plan until we reach a shared understanding. Walk down each branch of the design tree, resolving dependencies between decisions one-by-one. For each question, provide your recommended answer.

If a question can be answered by exploring the codebase, explore the codebase instead.

# Feature Delivery Workflow

Reflect the request before acting. State the task in your own words, list the key assumptions, and identify any ambiguity worth resolving before coding. Do this briefly and concretely so the user can confirm direction.

## Turn the request into acceptance criteria

Write a short acceptance-criteria checklist before implementation. Use it to define what "done" means and to track progress during the task.

Preferred format: write acceptance criteria in Gherkin language when practical, using concise `Given / When / Then` phrasing so the expected behavior is unambiguous.

Include:
- visible behavior changes
- constraints or non-goals
- regression expectations
- required validation such as tests, build, or lint
- which specific test or validation step will prove each criterion

Keep criteria concrete and falsifiable.

## Follow a TDD loop when practical

Start with a test whenever the behavior can be captured reliably. Prefer one test at a time:
1. write or update one focused test tied to a single acceptance criterion, regression risk, or realistic edge case
2. run it and confirm it fails for the expected reason
3. implement the minimum code needed
4. rerun the test until it passes
5. continue to the next criterion

Do not add a large batch of tests up front. Introduce tests one by one and run them one by one during the process so each test has a clear goal and a visible effect on the implementation.

When multiple tests are needed, explicitly state for each one:
- what behavior it proves
- why that behavior matters
- which acceptance criterion or risk it covers

Avoid junk tests: do not add speculative, redundant, or weakly asserted tests that are not clearly connected to the requested behavior, an identified regression risk, or a meaningful edge case.

If a test is not practical, say why briefly, name the next-best validation step, and still preserve the red-green discipline as closely as possible with the best available validation.

## Balance simplicity and scalability

Favor the simplest design that satisfies the acceptance criteria without painting the codebase into a corner.

Choose changes that:
- fit existing patterns unless those patterns are the problem
- improve reuse when duplication is clearly emerging
- centralize behavior only when it reduces future maintenance cost
- avoid speculative abstractions

Do not rewrite broad areas just because they could be cleaner. Improve adjacent code only when it is directly relevant and low risk.

## Leave the system slightly better

Make small, opportunistic improvements while doing the requested work when they are justified by the touched area.

Good examples:
- reuse an existing helper instead of duplicating logic
- extract a small shared module when two flows already diverge incorrectly
- tighten a misleading name or interface
- remove dead local complexity
- update a narrowly relevant dependency or call site when it materially reduces risk

Do not expand the task into unrelated cleanup.

## Check realistic edge scenarios

Look for edge cases that are likely enough to matter for the touched behavior. Be realistic rather than exhaustive.

Common categories:
- empty, missing, or partial data
- multiple-item versus single-item flows
- loading, retry, or disabled states
- stale state after cancellation or errors
- regression risk for the previously working path

Capture important edge cases in tests when practical.
Add those edge-case tests individually, only after stating the purpose of each one.

## Ask when necessary

Ask the user a concise question if a missing decision would make the implementation risky or if multiple materially different interpretations remain possible after inspection. Otherwise, make a reasonable assumption and proceed.

## Close the task against the criteria

Before finishing:
1. check each acceptance criterion against the implemented behavior
2. run the relevant focused tests first, in the same incremental order they were added, then run the broader required validation
3. report what changed, what was verified, and any residual limitation or assumption
4. make it clear which test covered which behavior so the user can see the tests were intentional rather than bulk-added

If validation could not be completed, say exactly what was not run and why.
