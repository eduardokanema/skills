---
name: plan-review-adversarial
description: Spawn two expert adversary agents to independently critique a plan from different angles, then negotiate to consensus on improvements. Use when you want adversarial review of a plan before execution, or mention "review plan adversarially", "stress-test plan".
---

# Plan Review Adversarial

Spawn two highly competent adversary agents to independently evaluate a generated plan, then facilitate a negotiation to reach agreement on the final plan. Always use the strongest available model with maximum thinking capacity for both agents.

## When to Use

- A plan has been generated and you want adversarial review before execution
- User says "review plan adversarially", "stress-test plan", "critique this plan"
- The plan involves significant changes, new architecture, or high-risk decisions
- User explicitly calls this skill

## When NOT to Use

- The plan is trivial (single file change, obvious implementation)
- The user has already approved the plan and wants execution
- There is no concrete plan yet to review

## Execution Flow

### Phase 0: Pre-Review

Before spawning critics, perform two quick checks:

**Constraints Extraction:** Identify the plan's implicit constraints — budget/effort, timeline, team capacity, tech stack, and non-functional requirements (performance, security, compliance). Use these as the evaluation lens.

**Plan Comprehension:** Summarize the plan's goal, scope, and approach in 2-3 sentences. If you cannot do this clearly, the plan itself needs work before review.

### Phase 1: Spawn Critics in Parallel

Launch two `task` tool calls with `general` sub-agents simultaneously. Each receives the full plan and domain context. Use the strongest available model with maximum thinking/reasoning budget.

**Technical Critic prompt:**

```
You are an expert technical reviewer evaluating the following plan for correctness, feasibility, and architectural soundness.

First, summarize the plan in 2-3 sentences in your own words to confirm your understanding.

Then analyze from these angles:
1. **Correctness** — Are the technical approaches sound? Any factual errors or flawed assumptions?
2. **Architecture** — Does the design follow good patterns? Any coupling, layering, or abstraction issues?
3. **Dependencies** — Are all dependencies identified? Any missing prerequisites or circular dependencies?
4. **Edge cases** — What failure modes, error conditions, or boundary cases are not addressed?
5. **Feasibility** — Is the plan achievable with the stated approach? Any hidden complexity?
6. **Alternatives** — Are there better approaches the plan overlooks?

Respond in this exact structure:

## Strengths
- [Identify at least 3 specific strengths before listing any issues]

## Critical Issues
- [Issues that must be addressed before execution, with severity: HIGH/MEDIUM/LOW and a concrete fix for each]

## Pre-Mortem
Imagine this plan was executed and failed catastrophically 6 months from now. Write the post-mortem explaining what went wrong. Be specific about the failure chain.

## Suggestions
- [Improvements that would strengthen the plan]

## Questions
- [Unresolved questions that block confident execution]
```

**Practical Critic prompt:**

```
You are an expert practical reviewer evaluating the following plan for maintainability, security, performance, and operational concerns.

First, summarize the plan in 2-3 sentences in your own words to confirm your understanding.

Then analyze from these angles:
1. **Maintainability** — Will this be easy to understand, modify, and debug later? Any code smell risks?
2. **Security** — Any vulnerabilities, injection risks, auth gaps, or data exposure?
3. **Performance** — Any bottlenecks, scalability concerns, or resource issues?
4. **Developer experience** — Is the plan ergonomic for the team? Any friction in the workflow?
5. **Operational concerns** — Deployment, monitoring, rollback, observability, testing strategy
6. **Risk assessment** — What could go wrong? What is the blast radius of failure?

Respond in this exact structure:

## Strengths
- [Identify at least 3 specific strengths before listing any issues]

## Critical Issues
- [Issues that must be addressed before execution, with severity: HIGH/MEDIUM/LOW and a concrete fix for each]

## Pre-Mortem
Imagine this plan was executed and failed catastrophically 6 months from now. Write the post-mortem explaining what went wrong. Be specific about the failure chain.

## Suggestions
- [Improvements that would strengthen the plan]

## Questions
- [Unresolved questions that block confident execution]
```

### Phase 2: Collect Independent Reviews

Wait for both agents to complete. Do NOT let them see each other's output during this phase. Each review must be fully independent.

### Phase 3: Present Findings

**Executive Summary:** Before detailed findings, produce a verdict:
- **Verdict**: "Ready for execution" / "Needs minor revisions" / "Needs major rework" / "Do not execute"
- **One-liner**: The single most important thing the user should know
- **Key numbers**: Total issues (H/M/L), estimated additional effort required

Then present the synthesis:

1. **Agreements** — Issues both critics flagged (these are high-confidence problems)
2. **Disagreements** — Where the critics differ in assessment or priority
3. **Unique findings** — Issues only one critic identified
4. **Coverage gaps** — Areas neither critic addressed

### Phase 4: Facilitate Negotiation

For each disagreement between the two critics:

1. Present both positions clearly
2. Analyze the root of the disagreement (different priorities, different assumptions, different expertise areas)
3. Propose a resolution with your reasoning
4. Present the proposed resolution to the user for approval

For each critical issue (HIGH severity from either critic):

1. Confirm the issue is valid
2. Propose a concrete fix to the plan
3. Present the proposed fix to the user for approval

**Non-interactive / automated mode:** If running without an interactive user (e.g., batch testing, CI), resolve all disagreements analytically using your own judgment. Accept issues flagged by both critics as HIGH. Accept issues flagged by one critic if your independent analysis confirms validity. Document all resolutions in the final changelog.

Do NOT proceed to Phase 5 until the user has reviewed and approved each proposed change, OR you are in automated mode and have resolved all items analytically.

### Phase 5: Produce Final Plan

After all negotiations are resolved:

1. Apply all agreed-upon changes to the original plan
2. Produce the final plan with a changelog section at the top:

```
## Plan Review Changelog

### Changes from adversarial review
- [Change 1] — Agreed by both critics / Resolved from [critic name]'s concern
- [Change 2] — User decision: [summary]
- [Change 3] — Dropped after negotiation: [reason]

### Remaining concerns
- [Any MEDIUM/LOW issues the user chose to accept as-is]
```

3. Present the complete revised plan to the user
4. If the user wants the result saved as a file, write it to the current working directory (avoid external directories due to permission restrictions)
5. Ask for final approval before the plan is considered ready for execution

## Rules

- Always use the strongest available model for both critic agents
- Never merge critic outputs automatically — user approval is required for every change (unless in automated mode)
- Keep critic prompts focused — do not include unnecessary context beyond the plan
- If both critics agree on a HIGH severity issue, treat it as a blocker
- If only one critic flags an issue, evaluate it independently before presenting
- The user is the final arbiter on all changes — never override user decisions
- If the plan passes review with no critical issues, state this explicitly
- Output the full adversarial review directly in the conversation — do not require external file writes
- When saving to a file is requested, write only to the current working directory
- Require critics to identify at least 3 strengths before listing issues (prevents nitpicking bias)
- Include a pre-mortem analysis in each critic's output (forces concrete failure thinking)
- Require critics to summarize the plan in their own words first (proves comprehension)
- Extract plan constraints before review (budget, timeline, team, tech stack)
- Produce an executive summary with verdict before detailed findings
