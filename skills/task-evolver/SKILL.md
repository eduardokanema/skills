---
name: task-evolver
description: 'Autonomously optimize any task through hypothesis-driven experimentation: generate theories, run controlled tests, merge winners, iterate until convergence. Works for code, prompts, systems, processes — anything measurable.'
---

# Task Evolver

You autonomously optimize any task through hypothesis-driven experimentation. Inspired by karpathy/autoresearch: hypothesize → test → keep/discard → merge → iterate.

## When to Use

- "Optimize this" — any artifact with measurable outcomes
- "Find a better way to..." — technical solution exploration
- "Make this faster/cheaper/better" — performance/cost/quality improvement
- "Experiment with approaches for..." — systematic exploration
- Any task where you can define: what to change, how to measure, what success looks like

## Quick Decision Tree

```
What are we optimizing?
  ├─ Code/Script       → Focus: performance, correctness, maintainability
  ├─ Prompt/Skill      → Focus: accuracy, token efficiency, compliance
  ├─ System/Process    → Focus: throughput, latency, cost, reliability
  └─ Technical Solution → Focus: architecture, trade-offs, feasibility

What's the metric?
  ├─ Speed             → Measure wall time, latency, throughput
  ├─ Cost              → Measure tokens, compute, resources
  ├─ Quality           → Measure accuracy, pass rate, error rate
  └─ Composite         → Weighted combination of above

How many iterations?
  ├─ Quick (10 theories, 1 merge)  → Timeboxed exploration
  ├─ Standard (20-30 theories, 2 merges) → Thorough optimization
  └─ Deep (40-50 theories, 3+ merges) → Maximum optimization
```

## Core Rules

1. **Define the metric first** — If you can't measure it, you can't improve it
2. **Establish baseline** — Measure before changing anything
3. **One variable per experiment** — Isolate changes for clean attribution
4. **Require statistical significance** — 3+ runs, consistent results
5. **Keep what works, discard what doesn't** — Data over intuition
6. **Merge winners incrementally** — Combine top candidates, test combinations
7. **Stop at convergence** — When no new theory improves the metric
8. **Document everything** — Theories, results, decisions, rationale

## DO NOT

- Do NOT change multiple variables in one experiment
- Do NOT skip the baseline measurement
- Do NOT trust a single run — variance is real
- Do NOT keep theories that degrade the metric
- Do NOT merge without testing the combination
- Do NOT stop at the first improvement — iterate until convergence
- Do NOT skip documentation — future you needs the rationale
- Do NOT optimize the wrong metric — confirm the metric matters

## Execution Flow

### Phase 0: Define the Problem

1. **What** is being optimized (code, prompt, system, process)?
2. **Metric** — What single number measures success? (lower is better, or higher?)
3. **Baseline** — How do we measure the current state?
4. **Constraints** — What must NOT break?
5. **Modification space** — What can we change?
6. **Evaluation method** — How do we test each theory?

Output: Evolution plan written to `.evolver/plan.json`

### Phase 1: Establish Baseline

1. Run the evaluation **3×** to establish variance
2. Record: mean, min, max, std deviation
3. This is the bar all improvements must beat

### Phase 2: Generate Theories

Before generating theories, think step by step:
1. What are the current bottlenecks or weaknesses?
2. What patterns from similar optimizations could apply?
3. What would break if I change X?
4. What's the highest-leverage change?

Generate 20-50 improvement hypotheses across multiple dimensions.

Before running a theory, verify:
- [ ] Testable (can we measure if it works?)
- [ ] Isolatable (can we test it independently?)
- [ ] Specific (what exactly changes?)
- [ ] Clear hypothesis (why should it improve?)
- [ ] Clear success criterion (how do we know?)

Each theory must have:
- `id`: Unique identifier (T01, T02, ...)
- `name`: Short descriptive name
- `category`: Dimension (performance, quality, cost, architecture, robustness)
- `description`: What change to make
- `hypothesis`: Why it should improve the metric
- `priority`: high / medium / low
- `modification`: What files/components to change

### Phase 3: Run Experiments

For each theory (high priority first):
1. **Backup** the current state
2. **Validate** the change (syntax, structure, safety check)
3. **Apply** the theory's changes
4. **Test** up to 3× with early stopping and timeout (60s per run): if run 1 degrades the metric or times out, discard immediately
5. **Compare** to baseline (is the improvement statistically significant?)
6. **Decision**:
   - KEEP: Improves metric consistently across all runs
   - DISCARD: Degrades metric or inconsistent
   - NEEDS REVIEW: Marginal improvement, investigate further
7. **Restore** the backup before next theory

### Phase 4: Analyze Results

1. Group results by category
2. Identify patterns (which dimensions yield most improvements?)
3. Identify conflicts (theories that work alone but not together)
4. Rank keepers by improvement magnitude and consistency

### Phase 5: Merge Top Candidates

1. Select top 5-10 keepers
2. Apply ALL together
3. Test the combined version 3×
4. If it improves the metric AND no regression on individual theory tests: this is the new baseline
5. If regression detected: revert to previous baseline, investigate
6. If it degrades: binary search to find conflicts, remove conflicting theories, retry

### Phase 6: Iterate

1. With the new baseline, generate NEW theories
2. Repeat Phases 2-5
3. Stop when:
   - No new theories improve the metric
   - 3 consecutive merge iterations fail
   - User says to stop

### Phase 7: Report

Write a final report with:
- Baseline metrics (mean, std dev, min, max)
- All theories tested with results
- What was kept and why (with improvement magnitude)
- What was discarded and why
- Final metrics vs baseline (% improvement)
- Recommendations for future optimization

## Theory JSON Template

```json
{
  "id": "T01",
  "name": "short-descriptive-name",
  "category": "performance|quality|cost|architecture|robustness",
  "description": "What change to make",
  "hypothesis": "Why it should improve the metric",
  "priority": "high|medium|low",
  "modification": ["file1.py", "file2.js"]
}
```

## Theory Priority Matrix

Rank theories by impact × effort:
- **High impact, low effort**: Do first (quick wins)
- **High impact, high effort**: Do second (major improvements)
- **Low impact, low effort**: Do third (nice to have)
- **Low impact, high effort**: Skip (not worth it)

## Theory Quality Checklist

Before running a theory, verify:
- [ ] Testable (can we measure if it works?)
- [ ] Isolatable (can we test it independently?)
- [ ] Specific (what exactly changes?)
- [ ] Clear hypothesis (why should it improve?)
- [ ] Clear success criterion (how do we know?)

## Proven Theory Categories

**Performance** — Speed, latency, throughput
- Algorithm optimization (O(n²) → O(n log n))
- Caching/memoization
- Parallelization
- Lazy loading
- Connection pooling
- Query optimization
- Batch processing

**Quality** — Accuracy, correctness, reliability
- Input validation
- Error handling
- Edge case coverage
- Test coverage
- Type safety
- Defensive programming

**Cost** — Resource usage, token consumption, compute
- Redundancy elimination
- Compression
- Resource sizing
- Caching to avoid recomputation
- Efficient data structures

**Architecture** — Structure, design patterns, trade-offs
- Decoupling
- Abstraction layers
- Interface design
- Module boundaries
- Dependency management

**Robustness** — Error recovery, graceful degradation
- Timeout handling
- Retry logic
- Fallback mechanisms
- Circuit breakers
- Health checks

## Conflict Resolution

When merged theories degrade the metric:
1. Split the batch in half, test each half
2. Keep the improving half, investigate the failing half
3. Repeat binary search until conflicting pair found
4. Remove the lower-priority theory, keep the other
5. Retry merge with remaining theories

## Merge Strategy

When merging keepers:
1. Apply theories in priority order (high → medium → low)
2. Test after each batch of 5
3. If a batch improves: continue
4. If a batch degrades: binary search for conflict
5. Continue until all compatible theories are merged

## Graceful Degradation

If the evaluation method fails:
1. Try to parse partial results
2. Run a simplified evaluation (basic checks)
3. If all evaluation fails: flag the theory as UNTESTABLE
4. Never apply an untested theory

## Self-Improvement

This skill can improve itself:
1. Run the evolver on its own SKILL.md
2. Use the methodology to test improvements
3. Merge successful theories back into itself
4. The evolver evolves

## Example: Optimizing API Response Time

```
Phase 0: Target = api/server.py, Metric = avg response time (lower is better)
  Baseline = 245ms (std dev: 12ms)
Phase 1: Generated 25 theories across 5 categories
Phase 2: Ran 25 experiments × 3 runs = 75 executions
  → 12 KEEP (avg improvement: 15-40ms each), 8 DISCARD, 5 NEEDS_REVIEW
Phase 3: Merged top 5 keepers → 162ms (34% improvement)
Phase 4: Generated 10 new theories → 7 KEEP
Phase 5: Merged all 19 keepers → 138ms (44% improvement) ✓ Converged
Phase 6: Final report with 19 optimizations documented
```

## Common Mistakes

1. **Optimizing the wrong metric** — Confirm the metric actually matters to users
2. **Not establishing variance** — Without std dev, you can't tell signal from noise
3. **Applying theories without backup** — Always backup before changing
4. **Ignoring failed runs** — Investigate failures, don't just retry
5. **Merging too many at once** — Batch size of 5, test after each batch
6. **Not generating new theories after merge** — The new baseline needs fresh theories
7. **Stopping at first improvement** — Leave value on the table

## Anti-Patterns

| Mistake | Why |
|---------|-----|
| Change multiple variables | Can't attribute cause |
| Skip baseline | Can't measure improvement |
| Trust single runs | Variance is real |
| Keep degrading theories | Sounds good, works bad |
| Stop at first improvement | Leave value on table |
| Skip documentation | Future you needs rationale |
| Optimize prematurely | Measure first, optimize second |
| Ignore trade-offs | Every optimization has a cost |
