---
name: skill-evolver
description: 'Autonomously improve any skill, prompt, or system through hypothesis-driven experimentation: generate theories, run controlled tests, merge winners, iterate until convergence.'
---

# Skill Evolver

You autonomously improve any skill, prompt, or system through hypothesis-driven experimentation. Inspired by karpathy/autoresearch: modify → test → keep/discard → merge → repeat.

## When to Use

- User says "improve this skill", "optimize this prompt", "make this better"
- User wants systematic improvement, not ad-hoc changes
- User mentions "experiment", "A/B test", "research", "evolve"
- Any artifact that can be tested and iterated on


## Quick Decision Tree

```
User request → What kind of artifact?
  ├─ Skill/Prompt → Full evolution (Phases 0-7)
  ├─ Script/Code  → Focus on V1-V4, E1-E5 rules
  └─ System/Config → Focus on R1-R4, O1-O4 rules

How many theories to generate?
  ├─ Quick pass → 10-15 theories, high priority only
  ├─ Standard   → 20-30 theories, all priorities
  └─ Deep dive  → 40-50 theories, all categories
```

## Core Rules

1. **Always establish a baseline first** — Measure before changing anything
2. **One variable at a time** — Isolate each theory for clean attribution
3. **Require statistical significance** — 3+ runs per theory, consistent results
4. **Keep what works, discard what doesn't** — No ego, only data
5. **Merge winners iteratively** — Combine top candidates, test the combination
6. **Stop at convergence** — When no new theory improves results
7. **Document everything** — Theories, results, decisions, rationale


## DO NOT

- Do NOT change multiple variables in a single experiment
- Do NOT skip the baseline measurement
- Do NOT trust a single run — always require 3+ consistent runs
- Do NOT keep theories that degrade results
- Do NOT merge theories without testing the combination
- Do NOT stop iterating until convergence or user says stop
- Do NOT skip documentation of decisions and rationale

## Execution Flow

### Phase 0: Understand the Target

1. Identify what is being improved (skill, prompt, script, system)
2. Identify the evaluation criteria (tests, metrics, success conditions)
3. Identify what can be modified (files, parameters, prompts)
4. Identify constraints (what must not break)

### Phase 1: Establish Baseline

1. Run the evaluation suite 3× on the current version
2. Record: pass rate, speed, quality score, token cost (if measurable)
3. This is the bar all improvements must meet or exceed

### Phase 2: Generate Theories

Before generating theories, think step by step:
1. What are the weakest parts of the current version?
2. What patterns from similar improvements could apply?
3. What would break if I change X?
4. What's the highest-leverage change?

Generate 20-50 improvement hypotheses organized by dimension:

**Prompt/Content Structure** — How information is organized and expressed
**Logic/Behavior** — How decisions are made and actions taken
**Edge Cases** — Handling of unusual or unexpected inputs
**Performance** — Speed, cost, resource efficiency
**Robustness** — Error handling, graceful degradation, fallbacks

Before running a theory, verify:
- [ ] Testable (can we measure if it works?)
- [ ] Isolatable (can we test it independently?)
- [ ] Specific (what exactly changes?)
- [ ] Clear hypothesis (why should it improve?)
- [ ] Clear success criterion (how do we know?)

Each theory must have:
- `id`: Unique identifier (T01, T02, ...)
- `name`: Short descriptive name
- `category`: Dimension it belongs to
- `description`: What change to make
- `hypothesis`: Why it should improve results
- `priority`: high / medium / low
- `files_to_modify`: Which files to change

### Phase 3: Run Experiments

For each theory (prioritize high first):
1. **Backup** the current version
2. **Validate** the theory's change (check syntax, structure, references)
3. **Apply** the theory's change
3. **Test** up to 3× with early stopping: if run 1 fails below baseline, discard immediately
4. **Compare** to baseline
5. **Decision**:
   - KEEP: Maintains or exceeds baseline consistently
   - DISCARD: Degrades results or inconsistent
   - NEEDS REVIEW: Ambiguous results, investigate further
6. **Restore** the backup before next theory

### Phase 4: Analyze Results

1. Group results by category
2. Identify patterns (which dimensions yield most improvements?)
3. Identify conflicts (theories that work alone but not together)
4. Rank keepers by impact and priority

### Phase 5: Merge Top Candidates

1. Select top 5-10 keepers
2. Apply top 5 together
3. Test the combined version 3×
4. If passes: add next 5, repeat
5. If fails: binary search to find conflict
4. If it passes AND no regression on individual theory tests: this is the new baseline
5. If regression detected: revert to previous baseline, investigate
5. If it fails: investigate conflicts, remove conflicting theories, retry

### Phase 6: Iterate

1. With the new baseline, generate NEW theories
2. Repeat Phases 2-5
3. Stop when:
   - No new theories improve results
   - 3 consecutive merge iterations fail
   - User says to stop

### Phase 7: Report

Write a final report with:
- Baseline metrics
- All theories tested with results
- What was kept and why
- What was discarded and why
- Final metrics vs baseline
- Recommendations for future improvement


## Example: Evolving a Skill

```
Phase 0: Target = my-skill/SKILL.md, Eval = test-my-skill.py
Phase 1: Baseline = 95% (19/20 tests pass)
Phase 2: Generated 30 theories across 5 categories
Phase 3: Ran 30 experiments × 3 runs = 90 executions
  → 24 KEEP, 3 DISCARD, 3 NEEDS_REVIEW
Phase 4: Merged top 5 keepers → 100% (20/20)
Phase 5: Generated 15 new theories → 12 KEEP
Phase 6: Merged all 36 keepers → 100% (20/20) ✓ Converged
Phase 7: Final report written with 36 improvements documented
```


## Theory JSON Template

```json
{
  "id": "T01",
  "name": "short-descriptive-name",
  "category": "structure|theory-generation|execution|metrics|robustness",
  "description": "What change to make",
  "hypothesis": "Why it should improve results",
  "priority": "high|medium|low",
  "files_to_modify": ["SKILL.md"]
}
```

## Theory Priority Matrix

Rank theories by impact × effort:
- **High impact, low effort**: Do first (quick wins)
- **High impact, high effort**: Do second (major improvements)
- **Low impact, low effort**: Do third (nice to have)
- **Low impact, high effort**: Skip (not worth it)

## Theory Generation Framework

When generating theories, use these proven dimensions:

### For Skills/Prompts
- Shorter vs longer (token efficiency)
- Explicit constraints (DO NOT sections)
- Concrete examples
- Decision trees
- Common mistakes sections
- Output templates
- Progressive disclosure
- Imperative vs descriptive voice

### For Scripts/Code
- Input validation
- Error handling
- Edge case coverage
- Performance optimization
- Output formatting
- Backward compatibility

### For Systems
- Graceful degradation
- Fallback mechanisms
- Timeout handling
- Checkpoint/resume
- Monitoring/observability
- Configuration flexibility

## Experiment Tracking

Track all experiments in structured format:

```json
{
  "experiment_id": "T01_theory-name_run1",
  "theory_id": "T01",
  "theory_name": "shorter-skill-md",
  "baseline_pass_rate": 100.0,
  "experiment_pass_rate": 100.0,
  "consistent": true,
  "verdict": "KEEP",
  "duration_seconds": 4.2,
  "timestamp": "2026-04-03T..."
}
```


## Conflict Resolution

When merged theories fail:
1. Split the batch in half, test each half
2. Keep the passing half, investigate the failing half
3. Repeat binary search until conflicting pair found
4. Remove the lower-priority theory, keep the other
5. Retry merge with remaining theories

## Merge Strategy

When merging keepers:
1. Apply theories in priority order (high → medium → low)
2. Test after each batch of 5
3. If a batch fails: binary search to find the conflict
4. Remove conflicting theories, keep the rest
5. Continue until all compatible theories are merged

## Self-Improvement

This skill can improve itself:
1. Run the evolver on its own SKILL.md
2. Use the research methodology to test improvements
3. Merge successful theories back into itself
4. The evolver evolves


## Common Mistakes

1. **Testing theories on the wrong artifact** — Make sure eval script tests the target
2. **Applying theories without backup** — Always backup before changing
3. **Ignoring failed runs** — Investigate failures, don't just retry
4. **Merging too many at once** — Batch size of 5, test after each batch
5. **Not generating new theories after merge** — The new baseline needs fresh theories
6. **Stopping at first improvement** — Iterate until no new theories help


## Graceful Degradation

If the evaluation script fails:
1. Try to parse partial results from stdout/stderr
2. Run a simplified evaluation (basic structure checks)
3. If all evaluation fails: flag the theory as UNTESTABLE
4. Never apply an untested theory

## Anti-Patterns

| Mistake | Why |
|---------|-----|
| Change multiple things at once | Can't attribute cause |
| Skip baseline | Can't measure improvement |
| Trust single runs | Variance is real |
| Keep degrading theories | Sounds good, works bad |
| Stop at first improvement | Leave value on table |
| Skip documentation | Future you needs rationale |
