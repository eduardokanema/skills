# Model Routing

Assign the cheapest model that can do the job well. Escalate only on real triggers.

## Pre-Flight Complexity Estimation

Estimate complexity objectively before routing:
- LOC in write_scope: <100 = low, 100-500 = medium, >500 = high
- Number of dependencies: <3 = low, 3-10 = medium, >10 = high
- Type of change: add = low, modify = medium, refactor = high
- Use the highest estimate across all dimensions

## Pre-Flight Complexity Estimation

Estimate complexity objectively before routing:
- LOC in write_scope: <100 = low, 100-500 = medium, >500 = high
- Number of dependencies: <3 = low, 3-10 = medium, >10 = high
- Type of change: add = low, modify = medium, refactor = high
- Use the highest estimate across all dimensions

## Dynamic Routing by File Count

As a secondary signal, use file count in write_scope:
- 1-2 files: `fast` model (unless complexity says otherwise)
- 3-5 files: `balanced` model
- 6+ files: `deep` model

Use the higher of complexity-based or file-count-based routing.

## Pre-Flight Complexity Estimation

Estimate complexity objectively before routing:
- LOC in write_scope: <100 = low, 100-500 = medium, >500 = high
- Number of dependencies: <3 = low, 3-10 = medium, >10 = high
- Type of change: add = low, modify = medium, refactor = high
- Use the highest estimate across all dimensions

## Dynamic Routing by File Count

As a secondary signal, use file count in write_scope:
- 1-2 files: `fast` model (unless complexity says otherwise)
- 3-5 files: `balanced` model
- 6+ files: `deep` model

Use the higher of complexity-based or file-count-based routing.

## Routing Matrix

| Complexity | Model Profile | Cost Tier | Use Case |
|------------|---------------|-----------|----------|
| `low` | `fast` | $ | Boilerplate, renames, simple edits, formatting |
| `medium` | `balanced` | $$ | Standard features, tests, integrations, CRUD |
| `high` | `deep` | $$$ | Complex logic, architecture, debugging, refactors |
| `investigation` | `balanced` | $$ | Exploratory tasks with unknown scope |

## Budget Policies

| Policy | Behavior |
|--------|----------|
| `cost-optimized` | Default to `fast` model, escalate only on failure |
| `balanced` | Match model to complexity (use routing matrix) |
| `quality-first` | Default to `balanced` model, use `deep` for anything non-trivial |

## Escalation Triggers

Escalate to a higher model profile only when:
1. Two failed attempts on the same blocker
2. Hidden dependency outside the owned scope
3. Repeated test failures with unclear cause
4. Need to change shared infrastructure or core abstractions
5. Ambiguous requirements that need deep reasoning

## De-escalation Triggers

De-escalate to a cheaper model when:
1. The remaining work is mechanical (renaming, plumbing)
2. Adding tests around already-known behavior
3. Only gathering facts for the supervisor
4. Previous attempt succeeded with a cheaper model

## Retry Escalation Ladder

On sub-task failure, escalate the model automatically:
- **Retry 1**: Escalate one tier (fast→balanced, balanced→deep), pass error context
- **Retry 2**: Escalate to user with full transcript

**De-escalation**: If a retry succeeds, record that the original complexity was overestimated. Future similar tasks should use the lower model.

## De-escalation Triggers

On sub-task failure, escalate the model automatically:
- **Retry 1**: Escalate one tier (fast→balanced, balanced→deep), pass error context
- **Retry 2**: Escalate to user with full transcript

**De-escalation**: If a retry succeeds, record that the original complexity was overestimated. Future similar tasks should use the lower model.

## De-escalation Triggers

On sub-task failure, escalate the model automatically:
- **Retry 1**: Same model, pass error context from previous attempt
- **Retry 2**: Escalate one tier (fast→balanced, balanced→deep), pass full transcript
- **Retry 3**: Escalate to user with transcript excerpt and error summary

## Context Window Considerations

For files >500 lines or >10 dependencies:
- Prefer models with larger context windows
- Split into smaller sub-tasks if context is limited
- Include only directly relevant files in read_scope

## Context Window Considerations

For files >500 lines or >10 dependencies:
- Prefer models with larger context windows
- Split into smaller sub-tasks if context is limited
- Include only directly relevant files in read_scope

## Cost Tracking

Track estimated token usage per sub-task:
- `fast` model: ~1-5K tokens
- `balanced` model: ~5-20K tokens
- `deep` model: ~20-100K tokens

Use this to estimate total task cost before execution and adjust routing if needed.
