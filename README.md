# Eduardo's Agent Skills

Personal collection of agent skills for AI coding agents.

Supports **OpenCode**, **Claude Code**, **Codex**, **Cursor**, and [41+ more agents](https://github.com/vercel-labs/skills#supported-agents).

## Install

```bash
npx skills add eduardokanema/skills
```

### List Available Skills

```bash
npx skills add eduardokanema/skills --list
```

### Install Specific Skills

```bash
npx skills add eduardokanema/skills --skill business-idea-validation
npx skills add eduardokanema/skills --skill plan-review-adversarial
npx skills add eduardokanema/skills --skill integration-tdd
npx skills add eduardokanema/skills --skill reproduce-first
npx skills add eduardokanema/skills --skill retrospective
npx skills add eduardokanema/skills --skill human-language
npx skills add eduardokanema/skills --skill watch-change
npx skills add eduardokanema/skills --skill skill-evolver --skill task-evolver
```

### Install All Skills

```bash
npx skills add eduardokanema/skills --all
```

## Available Skills

### business-idea-validation

Run realistic startup and business idea validation before recommending research, landing pages, specialist diligence, MVPs, capital spend, or no-go decisions.

**Use when:** You need to validate a startup idea, business concept, regulated venture, market opportunity, go/no-go decision, or founder/company feasibility before building.

### plan-review-adversarial

Spawn two expert adversary agents to independently critique a plan from different angles, then negotiate to consensus on improvements.

**Use when:** You want adversarial review of a plan before execution, or mention "grill me", "review plan adversarially", "stress-test plan".

### integration-tdd

Build integrations with external APIs or services using a disciplined TDD loop: research docs and auth, probe real endpoints to capture exact request/response shapes, write fixture-backed integration tests, implement the code until tests pass, then verify against the live endpoint.

**Use when:** You need to integrate a new API, add an integration layer, implement a connector, or build a client for an external service.

### reproduce-first

Debugging discipline: reproduce the reported bug, ideally as a failing test, before proposing or applying any fix.

**Use when:** The user reports a bug, unexpected behavior, error, crash, regression, or asks why something is broken, not working, or wrong.

### retrospective

Create an evidence-grounded retrospective for a completed coding or agent session and save it under `.spec/repospectives/<date>-<slug>.md`.

**Use when:** You want `/retrospective`, a retro, session review, post-mortem, lessons learned, what went well or wrong, or concrete improvement actions.

### skill-evolver

Autonomously improve any skill, prompt, or system through hypothesis-driven experimentation: generate theories, run controlled tests, merge winners, iterate until convergence.

**Use when:** "improve this skill", "optimize this prompt", "experiment", "A/B test", "evolve".

### skill-tracker

Track skill usage patterns to enable data-driven skill improvements. Opt-in tracking that logs minimal metadata to a central usage log for the skill-evolver to analyze.

**Use when:** You want to collect usage data on skill invocations for later analysis and optimization.

### task-evolver

Autonomously optimize any task through hypothesis-driven experimentation: generate theories, run controlled tests, merge winners, iterate until convergence. Works for code, prompts, systems, processes — anything measurable.

**Use when:** "Optimize this", "Find a better way", "Make this faster/cheaper/better", "Experiment with approaches".

### task-supervisor

Supervise task execution by planning sub-tasks, detecting write collisions, routing to cost-effective models, monitoring agents, and reviewing results until completion.

**Use when:** Multi-part features, parallel tasks, or tasks mentioning "plan", "delegate", "supervise".

### human-language

Make a work email or chat message read as typed by a busy person, not generated: random habits, sentences borrowed from a private bank of the person's own sent mail, an overlap check against the notes, and a cold read by a fresh subagent.

**Use when:** Drafting an email, Teams or Slack message someone will send under their own name, or asked "make it sound human" / "does this sound like AI".

### watch-change

Watch a change after it lands at checkpoints (1h, 3h, 12h by default), polling a per-change check every 10 minutes. On an issue, fix it test first and restart the schedule, up to three restarts.

**Use when:** You shipped a job, deploy or automation change whose failures only show up over time, or asked to "monitor this overnight" / "soak this".

## License

MIT
