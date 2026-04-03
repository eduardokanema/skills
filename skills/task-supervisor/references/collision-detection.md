# Collision Detection

Detect and resolve write scope overlaps before execution to prevent conflicting edits.

## Pre-Execution Analysis

Run `scripts/check_collisions.py --read-write` on the manifest before launching any sub-tasks.

### Overlap Types

1. **Write-Write**: Two sub-tasks write to the same file or overlapping directories
2. **Read-Write**: One sub-task writes to a file that another sub-task reads
3. **Directory Containment**: One sub-task writes to `src/` and another to `src/api/`
4. **Wildcard Overlap**: One sub-task writes to `src/**` and another to `src/api/handler.ts`

### Resolution Strategies

| Overlap Type | Resolution |
|--------------|------------|
| Write-Write (same file) | Sequentialize (add `depends_on`) or merge into single sub-task |
| Write-Write (directory) | Narrow the broader scope to specific files |
| Read-Write | Make the reader depend on the writer (`depends_on`) |
| Wildcard | Replace wildcard with explicit file list |

## Read-Write Collision Detection

The most common real-world race condition: sub-task A writes `types.ts`, sub-task B reads `types.ts` and writes `consumer.ts`. If B runs before A finishes, B reads stale or non-existent data.

**Rule**: If sub-task A's `write_scope` overlaps with sub-task B's `read_scope`, B must depend on A.

Exception: if both sub-tasks read the same file but neither writes to it, no collision (read-read is safe).

## Runtime Monitoring

During execution, monitor for:

1. **Scope violations**: Writes outside declared `write_scope`
2. **Unexpected files**: Files modified that aren't in any sub-task's scope
3. **Concurrent writes**: Two sub-tasks writing to the same file simultaneously

## Collision Prevention Rules

1. Each sub-task must declare its `write_scope` explicitly (except investigation subtasks)
2. No two sub-tasks with parallel execution can have overlapping write scopes
3. No sub-task can read a file that another parallel sub-task writes
4. If overlap is found: sequentialize or merge
5. Runtime: flag any write outside declared scope as a violation

## Common Bad Splits

- Two sub-tasks both editing the same config file
- One sub-task owning `src/**` and another owning `src/api/`
- One sub-task changing a type definition while another changes consumers
- One sub-task editing a shared utility while another edits a feature that uses it
- Sub-task A edits `Button.tsx`, sub-task B edits `Button.test.tsx` (semantic coupling — B's tests will fail if A's API changes)

## Good Splits

- Sub-task A: `src/components/Button.tsx` + `src/components/Button.test.tsx`
- Sub-task B: `src/components/Input.tsx` + `src/components/Input.test.tsx`
- Sub-task C: `src/api/handler.ts` + `src/api/handler.test.ts`
- Sub-task D: `src/utils/format.ts` + `src/utils/format.test.ts`

Each sub-task owns its files completely, no overlaps.

## Shared Config Files

These files are common collision sources and should always be sequentialized:
- `package.json`, `pyproject.toml`, `Cargo.toml` (dependency files)
- `tsconfig.json`, `jsconfig.json` (config files)
- `.eslintrc`, `.prettierrc` (linting config)
- `webpack.config.js`, `vite.config.ts` (build config)

If any sub-task writes to these, all other sub-tasks that read them must depend on it.

## Shared Config Files

These files are common collision sources and should always be sequentialized:
- `package.json`, `pyproject.toml`, `Cargo.toml` (dependency files)
- `tsconfig.json`, `jsconfig.json` (config files)
- `.eslintrc`, `.prettierrc` (linting config)
- `webpack.config.js`, `vite.config.ts` (build config)

If any sub-task writes to these, all other sub-tasks that read them must depend on it.

## Limitations

Collision detection is a **best-effort heuristic**, not a guarantee:
- Does not resolve symlinks
- Does not handle glob patterns beyond `/**`
- Does not detect semantic coupling (e.g., API changes breaking consumers)
- Case-sensitivity depends on the filesystem

Post-execution: compare actual file changes against declared scopes to improve future predictions.
