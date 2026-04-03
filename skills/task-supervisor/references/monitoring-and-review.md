# Monitoring and Review

Monitor execution via status files, review results, and iterate until completion.

## Monitoring Protocol

1. **Single status file** - Read `.subagents/{run_id}/status.json` for all progress info
2. **File modification timestamps** - Check mtime of status.json for real-time updates
3. **Transcripts on-demand only** - Read `transcript.log` only for failed sub-tasks
4. **Track timing** - Record `started_at`, `finished_at`, and `duration_seconds` per sub-task
5. **Detect stalls** - If a sub-task is `"running"` for >`timeout_seconds` (default 300s), kill and mark as failed

1. **Single status file** - Read `.subagents/{run_id}/status.json` for all progress info
2. **File modification timestamps** - Check mtime of status.json for real-time updates
3. **Transcripts on-demand only** - Read `transcript.log` only for failed sub-tasks
4. **Track timing** - Record `started_at`, `finished_at`, and `duration_seconds` per sub-task
5. **Detect stalls** - If a sub-task is `"running"` for >`timeout_seconds` (default 300s), kill and mark as failed

1. **Single status file** - Read `.subagents/{run_id}/status.json` for all progress info
2. **Transcripts on-demand only** - Read `transcript.log` only for failed sub-tasks
3. **Track timing** - Record `started_at`, `finished_at`, and `duration_seconds` per sub-task
4. **Detect stalls** - If a sub-task is `"running"` for >`timeout_seconds` (default 300s), kill and mark as failed

## Status State Machine

```
pending → running → done
              ↓
           failed → retry (max 2, with escalation) → escalated
```

## Retry Logic with Escalation

1. **Retry 1**: Same model, pass error context from previous attempt
2. **Retry 2**: Escalate one model tier (fast→balanced, balanced→deep), pass full transcript
3. **Retry 3**: Escalate to user with:
   - Sub-task description
   - Transcript excerpt (last 50 lines)
   - Error summary
   - Suggested fix

## Automatic Test Generation

If a sub-task has no test_command and no test files in write_scope:
1. Generate a basic test file based on the sub-task description
2. Add it to the sub-task's artifacts
3. Flag for manual review

## Automatic Test Generation

If a sub-task has no test_command and no test files in write_scope:
1. Generate a basic test file based on the sub-task description
2. Add it to the sub-task's artifacts
3. Flag for manual review

## Quality Gate

Before marking review as passed:
1. Run linting (if configured)
2. Run type checking (if configured)
3. Run full test suite
4. Verify no scope violations occurred
5. Verify all success criteria are met

## Automatic Test Generation

If a sub-task has no test_command and no test files in write_scope:
1. Generate a basic test file based on the sub-task description
2. Add it to the sub-task's artifacts
3. Flag for manual review

## Quality Gate

Before marking review as passed:
1. Run linting (if configured)
2. Run type checking (if configured)
3. Run full test suite
4. Verify no scope violations occurred
5. Verify all success criteria are met

## Review Process

1. Read `status.json` - if all sub-tasks `"done"`, proceed
2. For any `"failed"` sub-tasks: read their `transcript.log` to diagnose
3. Run the project's test suite (if applicable)
4. Update `status.json` with review results in the `review` field:
   ```json
   {
     "review": {
       "passed": true,
       "subtask_results": {
         "subtask-1": { "criteria_met": 2, "criteria_total": 2, "test_exit_code": 0 }
       },
       "total_duration_seconds": 120
     }
   }
   ```

## Dependency Validation

After all sub-tasks complete:
1. For each sub-task, verify its outputs are consistent with its dependencies
2. If a dependency changed since the dependent sub-task ran, mark for re-execution
3. Run integration tests that span multiple sub-tasks

## Dependency Validation

After all sub-tasks complete:
1. For each sub-task, verify its outputs are consistent with its dependencies
2. If a dependency changed since the dependent sub-task ran, mark for re-execution
3. Run integration tests that span multiple sub-tasks

## Iteration Loop

If `review.passed` is `false`:
1. Analyze failures
2. Identify dependent sub-tasks that need re-execution (if their dependencies changed)
3. Create new sub-tasks or update existing ones
4. Increment `iterations` in status.json
5. Go back to Phase 4 (Execute)
6. If `iterations` >= 3: escalate to user

## Checkpoint and Resume

After each sub-task completes:
1. Update status.json atomically
2. Record checkpoint timestamp
3. If interrupted, resume from last checkpoint
4. Skip completed sub-tasks on resume

## Checkpoint and Resume

After each sub-task completes:
1. Update status.json atomically
2. Record checkpoint timestamp
3. If interrupted, resume from last checkpoint
4. Skip completed sub-tasks on resume

## Snapshot and Restore

Before executing any sub-task:
1. Record checksums of all files in read_scope
2. If retry is needed, verify files haven't changed
3. If files changed, restore from backup or mark as stale

## Checkpoint and Resume

After each sub-task completes:
1. Update status.json atomically
2. Record checkpoint timestamp
3. If interrupted, resume from last checkpoint
4. Skip completed sub-tasks on resume

## Snapshot and Restore

Before executing any sub-task:
1. Record checksums of all files in read_scope
2. If retry is needed, verify files haven't changed
3. If files changed, restore from backup or mark as stale

## Dependent Invalidation

When a sub-task's output changes in a later iteration:
1. Identify all sub-tasks that depend on it (directly or transitively)
2. Mark them for re-execution
3. Do NOT re-execute sub-tasks whose dependencies are unchanged

## Post-Execution Diff Validation

After execution completes:
1. Compare actual file changes against declared write_scope
2. Flag any files modified outside declared scope
3. Record accuracy metrics for future improvement
4. Update collision detection patterns based on findings

## Post-Execution Diff Validation

After execution completes:
1. Compare actual file changes against declared write_scope
2. Flag any files modified outside declared scope
3. Record accuracy metrics for future improvement
4. Update collision detection patterns based on findings

## Skill Improvement Data

After each execution, log:
- Total duration
- Number of sub-tasks
- Parallelism achieved (sub-tasks run concurrently / total sub-tasks)
- Model usage breakdown (how many fast/balanced/deep)
- Collision detection accuracy (predicted vs actual)
- Retry rate (sub-tasks that needed retries / total)
- Final result (passed/failed/escalated)

Use this data to improve routing decisions over time.
