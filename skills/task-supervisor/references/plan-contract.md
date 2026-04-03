# Plan Contract

The manifest JSON is the single source of truth for task planning, execution tracking, and review.

## Schema Version

All manifests must include `"$schema_version": "1.0"` for future compatibility.

## Top-Level Shape

```json
{
  "$schema_version": "1.0",
  "task": "Description of the overall task",
  "cwd": "/absolute/path/to/project",
  "run_id": "run-20240101-abc123",
  "subtasks": [],
  "execution_mode": "parallel",
  "budget_policy": "balanced",
  "max_retries": 2,
  "max_iterations": 3,
  "default_timeout_seconds": 300,
  "budget_cap_tokens": null,
  "rollback_plan": "Restore from git checkout or file backup",
  "budget_cap_tokens": null,
  "rollback_plan": "Restore from git checkout or file backup",
  "rollback_plan": "Restore from git checkout or file backup"
}
```

## Subtask Shape

```json
{
  "id": "subtask-1",
  "type": "implementation",
  "description": "What this subtask does",
  "write_scope": ["src/components/Button.tsx"],
  "read_scope": ["src/types.ts", "src/utils/"],
  "depends_on": [],
  "complexity": "medium",
  "model_profile": "balanced",
  "success_criteria": ["Button component renders", "Tests pass"],
  "risk_level": "medium",
  "risk_level": "medium",
  "test_command": "npm test -- Button",
  "timeout_seconds": 300
}
```

## Subtask Types

| Type | `write_scope` Required | `success_criteria` Format | Parallelizable |
|------|----------------------|--------------------------|----------------|
| `implementation` | Yes | Testable outcomes | Yes (if no collisions) |
| `test` | Yes (test files only) | Tests pass | Yes |
| `investigation` | No (or `"**"`) | Question to answer | No |
| `review` | No | Review checklist | No |

## Allowed Values

- `execution_mode`: `"parallel"`, `"sequential"`, `"solo"`
- `budget_policy`: `"cost-optimized"`, `"balanced"`, `"quality-first"`
- `complexity`: `"low"`, `"medium"`, `"high"`
- `model_profile`: `"fast"`, `"balanced"`, `"deep"`
- `type`: `"implementation"`, `"test"`, `"investigation"`, `"review"`

## Status File Shape (`.subagents/{run_id}/status.json`)

Single source of truth — no denormalization:

```json
{
  "run_id": "run-20240101-abc123",
  "state": "running",
  "started_at": "2024-01-01T00:00:00Z",
  "finished_at": null,
  "iterations": 1,
  "subtasks": {
    "subtask-1": {
      "state": "done",  # or "partial_success" if some criteria met  # or "partial_success" if some criteria met
      "model_profile": "balanced",
      "retries": 0,
      "started_at": "2024-01-01T00:00:00Z",
      "finished_at": "2024-01-01T00:01:00Z",
      "duration_seconds": 60,
      "estimated_tokens": null,
      "estimated_tokens": null,
      "error": null,
      "error_code": null  # e.g., "TIMEOUT", "SCOPE_VIOLATION", "TEST_FAILURE", "DEPENDENCY_ERROR"
      "error_code": null  # e.g., "TIMEOUT", "SCOPE_VIOLATION", "TEST_FAILURE", "DEPENDENCY_ERROR"
      "scope_violations": []
    },
    "subtask-2": {
      "state": "failed",
      "model_profile": "fast",
      "retries": 1,
      "started_at": "2024-01-01T00:00:00Z",
      "finished_at": "2024-01-01T00:00:30Z",
      "duration_seconds": 30,
      "error": "Exit code 1: ModuleNotFoundError",
      "scope_violations": []
    }
  },
  "review": {
    "passed": false,
    "subtask_results": {
      "subtask-1": { "criteria_met": 2, "criteria_total": 2, "test_exit_code": 0 },
      "subtask-2": { "criteria_met": 0, "criteria_total": 2, "test_exit_code": 1 }
    },
    "total_duration_seconds": 120,
    "lessons_learned": [],
    "lessons_learned": []
  }
}
```

## Path Rules

- Use repo-relative paths in `write_scope` and `read_scope`
- Directory paths should end with `/` or use `/**` wildcard
- Keep scopes as narrow as possible
- Prefer exact file paths over directory wildcards
- Investigation subtasks may use `"**"` for write_scope
