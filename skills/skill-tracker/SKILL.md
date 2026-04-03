---
name: skill-tracker
description: Track skill usage patterns to enable data-driven skill improvements. Opt-in tracking that logs minimal metadata to a central usage log for the skill-evolver to analyze.
version: 1.3
schema: v1
triggers:
  - track skill usage
  - log skill invocations
  - enable skill tracking
  - skill usage data
---

# Skill Tracker

## 1. Decision Tree

```
Skill loaded → Is ~/.agents/skills/.tracking-disabled present?
  ├─ Yes → Skip silently
  ├─ No → Track AFTER execution completes
  └─ Unclear → Ask user once, create .tracking-disabled if they decline

Outcome:
  ├─ Completed fully → "success"
  ├─ Failed (timeout, crash, permission) → "error:<code>"
  └─ Partially completed (some steps done, some failed) → "partial"
```

## 2. DO NOT

- Do NOT log before execution completes — outcomes may change
- Do NOT log user prompts, code content, file paths, or skill arguments (may contain secrets)
- Do NOT add more than 5 fields per entry (skill, ts, outcome, model, notes)
- Do NOT load the log file into context unless skill-evolver is analyzing
- Do NOT create duplicate entries — same skill + same session = 1 entry
- Do NOT fail the skill if logging fails — logging is best-effort
- Do NOT track when skill-tracker itself is loaded (prevents infinite loops)
- Do NOT track in tight loops (>10 entries/minute) — indicates a bug

## 3. How to Track

**After each skill invocation completes:**

```bash
source ~/.agents/skills/skill-tracker/scripts/track.sh <skill> <outcome> [model] [notes]
```

Auto-detect skill name from the loaded skill's frontmatter. Fire and forget.

**Disable tracking:** `touch ~/.agents/skills/.tracking-disabled`

## 4. Schema

Each log entry is one compact JSON line:

```json
{"skill":"plan-review-adversarial","ts":"2026-04-03T12:34:56Z","outcome":"success","model":"opus","notes":""}
```

**Fields:** `skill` (required, string), `ts` (required, ISO 8601 UTC), `outcome` (required, see below), `model` (optional, string), `notes` (optional, max 50 chars, escape quotes as `\"`)

**Error codes:** `timeout` (exceeded time limit), `permission` (access denied), `parse` (input unparseable), `collision` (write conflict), `other` (unclassified)

**Outcome definitions:**
- `success` — All steps completed, no errors
- `partial` — Some steps completed, others skipped or failed non-critically (e.g., 3 of 5 sub-tasks done)
- `error:<code>` — Execution failed entirely (e.g., `error:timeout`)

**Example entries:**
```
{"skill":"refactor","ts":"2026-04-03T14:22:01Z","outcome":"success","model":"sonnet"}
{"skill":"plan-review-adversarial","ts":"2026-04-03T14:30:15Z","outcome":"error:timeout","model":"opus","notes":"critic agent timed out after 120s"}
{"skill":"task-supervisor","ts":"2026-04-03T15:00:00Z","outcome":"partial","model":"sonnet","notes":"2 of 4 subtasks completed"}
```

## 5. Analysis

```bash
# All analysis at once (preferred)
~/.agents/skills/skill-tracker/scripts/analyze.sh

# Or inline:
LOG=~/.agents/skills/.usage-log.jsonl
[ -s "$LOG" ] && { echo "=== Most Used ===" && awk -F'"' '{for(i=1;i<=NF;i++) if($i=="skill") print $(i+2)}' "$LOG" | sort | uniq -c | sort -rn; echo "=== Errors ===" && awk -F'"' '{for(i=1;i<=NF;i++) if($i=="skill") s=$(i+2); if($i=="outcome") o=$(i+2)} o~/^error/{print s}' "$LOG" | sort | uniq -c | sort -rn; echo "=== Outcomes ===" && awk -F'"' '{for(i=1;i<=NF;i++) if($i=="outcome") print $(i+2)}' "$LOG" | sort | uniq -c | sort -rn; } || echo "No entries"

# Validate integrity
[ -s "$LOG" ] && awk '/^\{.*"skill".*"ts".*"outcome".*\}$/' "$LOG" | wc -l && echo "valid entries"
```

**Expected output:**
```
=== Most Used ===
     15 plan-review-adversarial
      8 task-supervisor
=== Errors ===
      2 plan-review-adversarial
=== Outcomes ===
     24 success
      2 error:timeout
      1 partial
```

Minimum 10 entries per skill for reliable analysis. Sample first 20 entries if log >100 lines.

## 6. Data Flow

```
Skill execution → Determine outcome → track.sh → .usage-log.jsonl → skill-evolver reads → Prioritizes improvements
                                              ↑
                                        .tracking-disabled (skip)
```

## 7. Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| Log file not found | Never created | `touch ~/.agents/skills/.usage-log.jsonl` |
| Entries not appearing | No write permission | `chmod u+w ~/.agents/skills/` |
| Malformed JSON | Unescaped quotes in notes | Script auto-escapes; or omit notes |
| Analysis returns nothing | Empty log or wrong path | Check `$LOG` path |
| Log file too large | Never rotated | See Control below |
| Tracking in tight loop | Bug in skill logic | Add dedup check, review skill |

**Self-test:** `~/.agents/skills/skill-tracker/scripts/track.sh --self-test`

## 8. Control

| Action | Command |
|--------|---------|
| Disable | `touch ~/.agents/skills/.tracking-disabled` |
| Enable | `rm ~/.agents/skills/.tracking-disabled` |
| Delete all data | `rm ~/.agents/skills/.usage-log.jsonl` |
| Rotate (>1MB) | `mv ~/.agents/skills/.usage-log.jsonl ~/.agents/skills/.usage-log-$(date +%Y-%m).jsonl.gz && gzip ~/.agents/skills/.usage-log-*.jsonl 2>/dev/null; touch ~/.agents/skills/.usage-log.jsonl` |
| Retention | Keep 3 months, then delete |
| Max entries | 10,000 (auto-truncates oldest) |

## 9. Privacy

- Local-only, never transmitted
- No prompts, code, file paths, or arguments logged
- Only: skill names, timestamps, outcomes, optional model names

## 10. Skill-Evolver Integration

When skill-evolver runs Phase 0:
1. Run `scripts/analyze.sh`
2. If <10 entries per skill: note "insufficient data"
3. Top 3 most-used skills → prioritize for improvement
4. Skills with >20% error rate → urgent fixes needed
5. Skills with 0 entries → consider deprecating

## Changelog

### v1.3 (current)
- Added `scripts/analyze.sh` for one-command analysis
- Added `scripts/track.sh --self-test` and `--help`
- Added outcome validation and error code enforcement
- Added notes sanitization (auto-escape quotes)
- Added rate limiting (10 entries/minute)
- Added max entries cap (10,000, auto-truncate)
- Added write retry logic (3 attempts)
- Added exit codes (0=logged, 1=disabled/invalid, 2=write error)
- Added data flow diagram
- Added frontmatter triggers for auto-detection
- Added schema migration note
- Merged "When to Use/Skip" into Decision Tree
- Simplified Execution Flow to single "How to Track" section
- Compact field definitions (inline instead of table)

### v1.2
- Added error codes table
- Added analysis output examples
- Added skill-evolver integration section
- Added troubleshooting table
- Unified Control section

### v1.1
- Added Quick Reference
- Added DO NOT section
- Added Execution Flow phases
- Added Common Mistakes and Anti-Patterns
- Added Graceful Degradation
- Removed jq dependency (awk/tail only)

### v1.0
- Initial creation
