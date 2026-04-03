# Experiment Contract

The JSON schema for tracking experiments, results, and merge decisions.

## Theory Shape

```json
{
  "id": "T01",
  "name": "shorter-skill-md",
  "category": "prompt-structure",
  "description": "Reduce SKILL.md by 40% - remove redundancy",
  "hypothesis": "Shorter prompts reduce token overhead without sacrificing accuracy",
  "priority": "high",
  "files_to_modify": ["SKILL.md"]
}
```

## Experiment Run Shape

```json
{
  "experiment_id": "T01_shorter-skill-md_run1",
  "theory_id": "T01",
  "theory_name": "shorter-skill-md",
  "category": "prompt-structure",
  "run_number": 1,
  "baseline_pass_rate": 100.0,
  "experiment_pass_rate": 100.0,
  "experiment_passed": 12,
  "experiment_total": 12,
  "consistent": true,
  "verdict": "KEEP",
  "duration_seconds": 4.2,
  "timestamp": "2026-04-03T00:00:00Z"
}
```

## Verdicts

| Verdict | Criteria |
|---------|----------|
| `KEEP` | Maintains or exceeds baseline across all runs |
| `DISCARD` | Degrades results or inconsistent |
| `NEEDS_REVIEW` | Ambiguous results, requires investigation |

## Analysis Shape

```json
{
  "baseline_pass_rate": 100.0,
  "total_theories": 50,
  "kept": 41,
  "discarded": 0,
  "needs_review": 0,
  "skipped": 9,
  "by_category": {
    "prompt-structure": { "tested": 10, "kept": 7, "avg_pass_rate": 100.0 },
    "collision-detection": { "tested": 8, "kept": 7, "avg_pass_rate": 100.0 }
  },
  "merge_iterations": 1,
  "final_pass_rate": 100.0
}
```

## Final Report Shape

```json
{
  "timestamp": "2026-04-03T00:00:00Z",
  "target": "task-supervisor skill",
  "baseline": { "pass_rate": 100.0, "runs": 3 },
  "final": { "pass_rate": 100.0, "runs": 3, "improvements": 41 },
  "theories_tested": 46,
  "theories_kept": 41,
  "merge_iterations": 1,
  "convergence_reached": true
}
```
