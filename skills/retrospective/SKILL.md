---
name: retrospective
description: Run concise, evidence-based session retrospectives for software or agentic development. Use when the user invokes /retrospective or asks for a retro, session review, post-mortem, lessons learned, what went well/wrong, improvement actions, or validation of retrospective quality across past sessions. Produces Markdown retrospectives under .spec/repospectives/date-slug.md with keep/drop/experiment decisions, confidence levels, tagged memory candidates, and optional validation scoring.
---

# Retrospective

Produce a concise, blameless retrospective for a completed coding task, agent session, PR, branch, repository, or workflow. Save the full artifact by default under the target repo's `.spec/repospectives/` directory.

## Workflow

1. Define the scope: repo, branch, PR, issue, session, time window, or task.
2. Gather evidence before judging.
3. Analyze patterns through the lenses below.
4. Write one Markdown file to `.spec/repospectives/<YYYY-MM-DD>-<slug>.md`.
5. Report the file path, the top findings, and bounded follow-up options.

If the user asks only to discuss, do not write a file. Otherwise, create `.spec/repospectives/` when missing and use the exact directory spelling `repospectives`.

## Evidence

Review what is available and relevant:

- Current conversation, stated goals, decisions, corrections, and verification results.
- `git status --short`, `git log --oneline -20`, changed files, and focused diffs or diff stats.
- Plan files under `.spec/plans/` and `.claude/plans/` when those directories exist.
- Existing skills, playbooks, retrospectives, or workflow docs when the scope overlaps them.
- Tests, builds, linters, type checks, smoke checks, screenshots, logs, CI, PR comments, or issue context mentioned or accessible in the session.
- External contracts for integrations: official docs, scopes/permissions, callback URLs, API versions, schemas/migrations, deployment env, provider dashboards, and runtime config.
- Tool usage: failed commands, retries, escalations, sub-agent coordination, and runtime checks.

Missing `.spec/plans/` or `.claude/plans/` is normal. Record unavailable evidence as `Not reviewed: <reason>` instead of guessing.

## Analysis Lens

- Agile: working software, user value, regular reflection and adjustment, simplicity.
- XP: communication, simplicity, feedback, courage, respect, small tested changes, technical excellence.
- DORA/Accelerate: small batches, fast/high-quality feedback, throughput and instability signals, user-centric outcomes, stable priorities.
- Agentic development: context quality, explicit specs, verifiable slices, human-in-loop judgment, version control, evaluation, reviewable AI-generated changes.

Use these lenses to find practical improvements, not to create ceremony.

## Output Rules

- Keep the retrospective short, actionable, and evidence-backed.
- Separate verified facts from inference.
- Prefer system and workflow causes over blame.
- Scrub secrets, credentials, tokens, private content, and excessive logs. If sensitive data appears, state that it was omitted.
- Do not invent metrics, incidents, tests, or team events.
- Every learning and action item must include evidence and a concrete next step.
- Add `Confidence: high|medium|low` to recommendations when evidence strength affects how strongly to act.
- Tag each learning or action item with one of: `[pattern]`, `[pitfall]`, `[preference]`, `[tool-tip]`, `[architecture]`.
- Do not silently write to platform or global memory. Put useful durable learnings in `Memory Candidates`; save them only when the user explicitly asks or the runtime has an approved auto-memory path.

## Template

```markdown
# <Title>

Date: <YYYY-MM-DD>
Scope: <repo/task/branch/PR/session>
Status: <completed|partial|blocked>

## Summary

- <1-3 bullets on outcome and main lesson>

## Evidence Reviewed

- <evidence inspected>
- Not reviewed: <reason>

## Accomplished

- <specific outcome, artifact, decision, or verified behavior>

## Went Well

- <evidence-backed success pattern>

## Went Wrong

- <evidence-backed friction, ambiguity, defect, rework, or missed check>

## Learnings

- [pattern] Confidence: <high|medium|low>. Evidence: <fact>. Next step: <concrete adjustment>.

## Keep

- [preference] Confidence: <high|medium|low>. Evidence: <fact>. Next step: <repeat or standardize this behavior>.

## Drop

- [pitfall] Confidence: <high|medium|low>. Evidence: <fact>. Next step: <stop or reduce this behavior>.

## Experiments

- [tool-tip] Confidence: <high|medium|low>. Evidence: <fact>. Next step: <small trial with a success check>.

## Action Items

- [architecture] Confidence: <high|medium|low>. Evidence: <fact>. Next step: <owner-free concrete action>.

## Memory Candidates

- [tag] <durable project/user/tool learning that may be worth saving if approved>
```

Use `None found in the inspected evidence.` for empty sections.

## Validation Mode

Use this mode when the user asks to validate or improve the retrospective skill against previous sessions.

1. Select a small sample of prior sessions, repos, retrospectives, memory notes, rollout summaries, or historical commits.
2. Separate past evidence from future evidence:
   - Past evidence: only what was available at the snapshot being reviewed.
   - Future evidence: later commits, sessions, logs, or outcomes used only for scoring.
3. For each earlier recommendation, ask: would it have predicted, prevented, or reduced friction in the later evidence?
4. Score each recommendation as `validated`, `partially-valid`, `invalid`, `too-vague`, or `not-testable`.
5. Identify improvements to this skill's evidence gathering, section design, tags, confidence wording, or action wording.
6. Draft project-level and global instruction candidates separately. Do not edit AGENTS.md, global instructions, memory files, or other artifacts without explicit user approval.

Use this compact validation addendum:

```markdown
## Retrospective Skill Validation

- Sample: <sessions/repos/artifacts reviewed>
- Past evidence: <what was available at the reviewed point>
- Future evidence: <later evidence used only for scoring>
- Scores: <validated|partially-valid|invalid|too-vague|not-testable by recommendation>
- Predictive wins: <earlier finding that helped or would have helped later work>
- Misses: <later issue the earlier retro failed to surface>
- Skill improvements: <specific change to the retrospective skill>
- Project instruction candidates: <repo-specific proposals, not applied>
- Global instruction candidates: <general proposals, not applied>
```

## Save And Report

After writing the file:

- Verify the path exists and skim the contents.
- Report the file path.
- Summarize the top 3 actions or experiments.
- Offer bounded follow-ups: create improvement tasks, update a playbook or skill, run validation mode, or trigger `/improve` for a skill gap.
