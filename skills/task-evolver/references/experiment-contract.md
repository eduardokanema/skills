# Experiment Contract

The JSON schema for tracking experiments, results, and merge decisions.

## Evolution Plan Shape (`.evolver/plan.json`)

```json
{
  "target": "api/server.py",
  "metric": "avg_response_time_ms",
  "metric_direction": "lower_is_better",
  "baseline": {
    "mean": 245.0,
    "std_dev": 12.0,
    "min": 230.0,
    "max": 260.0,
    "runs": 3
  },
  "constraints": ["Must not break /health endpoint", "Must support 100+ concurrent"],
  "modification_space": ["api/server.py", "api/middleware.py", "api/cache.py"],
  "evaluation": {
    "method": "benchmark.py",
    "command": "python3 benchmark.py --iterations 100",
    "parse_output": "avg_ms"
  }
}
```

## Theory Shape

```json
{
  "id": "T01",
  "name": "add-response-caching",
  "category": "performance",
  "description": "Add in-memory caching for GET endpoints with 5s TTL",
  "hypothesis": "Repeated identical requests will hit cache instead of re-computing",
  "priority": "high",
  "modification": ["api/middleware.py"]
}
```

## Experiment Run Shape

```json
{
  "experiment_id": "T01_add-response-caching_run1",
  "theory_id": "T01",
  "theory_name": "add-response-caching",
  "category": "performance",
  "run_number": 1,
  "baseline_mean": 245.0,
  "experiment_value": 198.0,
  "improvement_pct": 19.2,
  "consistent": true,
  "verdict": "KEEP",
  "duration_seconds": 12.4,
  "timestamp": "2026-04-03T00:00:00Z"
}
```

## Verdicts

| Verdict | Criteria |
|---------|----------|
| `KEEP` | Improves metric consistently across all runs |
| `DISCARD` | Degrades metric or inconsistent |
| `NEEDS_REVIEW` | Marginal improvement (<5%), requires investigation |
| `UNTESTABLE` | Evaluation failed, cannot determine |

## Analysis Shape

```json
{
  "baseline": { "mean": 245.0, "std_dev": 12.0 },
  "total_theories": 25,
  "kept": 12,
  "discarded": 8,
  "needs_review": 5,
  "by_category": {
    "performance": { "tested": 8, "kept": 5, "avg_improvement_pct": 22.3 },
    "quality": { "tested": 5, "kept": 3, "avg_improvement_pct": 8.1 }
  },
  "merge_iterations": 2,
  "final_mean": 138.0,
  "total_improvement_pct": 43.7
}
```

## Final Report Shape

```json
{
  "timestamp": "2026-04-03T00:00:00Z",
  "target": "api/server.py",
  "metric": "avg_response_time_ms",
  "baseline": { "mean": 245.0, "std_dev": 12.0 },
  "final": { "mean": 138.0, "std_dev": 8.0 },
  "total_improvement_pct": 43.7,
  "theories_tested": 25,
  "theories_kept": 19,
  "merge_iterations": 2,
  "convergence_reached": true
}
```
