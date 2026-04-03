#!/bin/bash
# track-skill: Append a skill usage entry to the central log
# Usage: track-skill <skill> <outcome> [model] [notes]
#        track-skill --help
#        track-skill --self-test
#
# Outcomes: success, partial, error:<code>
# Error codes: timeout, permission, parse, collision, other
#
# Exit codes: 0=logged, 1=disabled/invalid, 2=write error

LOG="$HOME/.agents/skills/.usage-log.jsonl"
DISABLED="$HOME/.agents/skills/.tracking-disabled"
RATE_LIMIT=10  # max entries per minute
MAX_ENTRIES=10000

# --- Help ---
if [ "$1" = "--help" ] || [ "$1" = "-h" ]; then
  echo "Usage: track-skill <skill> <outcome> [model] [notes]"
  echo "       track-skill --self-test"
  echo ""
  echo "Outcomes: success, partial, error:<code>"
  echo "Error codes: timeout, permission, parse, collision, other"
  echo ""
  echo "Exit codes: 0=logged, 1=disabled/invalid, 2=write error"
  exit 0
fi

# --- Self-test ---
if [ "$1" = "--self-test" ]; then
  echo "Running self-test..."
  mkdir -p "$(dirname "$LOG")"
  touch "$LOG" 2>/dev/null || { echo "FAIL: Cannot create log file"; exit 1; }
  [ -w "$LOG" ] || { echo "FAIL: Log file not writable"; exit 1; }
  TEST_TS=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  echo "{\"skill\":\"__test__\",\"ts\":\"$TEST_TS\",\"outcome\":\"success\"}" >> "$LOG" 2>/dev/null || { echo "FAIL: Cannot write to log"; exit 1; }
  tail -1 "$LOG" | grep -q '"__test__"' || { echo "FAIL: Write verification failed"; exit 1; }
  # Remove test entry
  grep -v '"__test__"' "$LOG" > "$LOG.tmp" && mv "$LOG.tmp" "$LOG"
  echo "PASS: All checks passed"
  exit 0
fi

# --- Skip if disabled ---
[ -f "$DISABLED" ] && exit 0

# --- Validate arguments ---
if [ -z "$1" ] || [ -z "$2" ]; then
  exit 1
fi

SKILL="$1"
OUTCOME="$2"
MODEL="${3:-}"
NOTES="${4:-}"

# Guard: empty skill name
[ -z "$SKILL" ] && exit 1

# Validate outcome format
case "$OUTCOME" in
  success|partial) ;;
  error:*)
    CODE="${OUTCOME#error:}"
    case "$CODE" in
      timeout|permission|parse|collision|other) ;;
      *) exit 1 ;;  # Invalid error code
    esac
    ;;
  *) exit 1 ;;  # Invalid outcome
esac

# Ensure log directory and file exist
mkdir -p "$(dirname "$LOG")" 2>/dev/null
touch "$LOG" 2>/dev/null || exit 2

# Rate limit check: reject if >RATE_LIMIT entries in last minute
if [ -s "$LOG" ]; then
  ONE_MIN_AGO=$(date -u -v-1M +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date -u +%Y-%m-%dT%H:%M:%SZ)
  RECENT=$(awk -v ts="$ONE_MIN_AGO" -F'"' '{for(i=1;i<=NF;i++) if($i=="ts") print $(i+2)}' "$LOG" | awk -v ts="$ONE_MIN_AGO" '$0 >= ts' | wc -l | tr -d ' ')
  [ "$RECENT" -ge "$RATE_LIMIT" ] && exit 0
fi

# Max entries check: truncate oldest if over limit
ENTRY_COUNT=$(wc -l < "$LOG" | tr -d ' ')
if [ "$ENTRY_COUNT" -ge "$MAX_ENTRIES" ]; then
  tail -n $((MAX_ENTRIES / 2)) "$LOG" > "$LOG.tmp" && mv "$LOG.tmp" "$LOG"
fi

# Sanitize notes: escape quotes, remove newlines, truncate to 50 chars
if [ -n "$NOTES" ]; then
  NOTES=$(echo "$NOTES" | tr -d '\n\r' | sed 's/"/\\"/g' | cut -c1-50)
fi

# Build timestamp
TS=$(date -u +%Y-%m-%dT%H:%M:%SZ 2>/dev/null)
[ -z "$TS" ] && exit 2

# Build JSON (compact, no spaces)
if [ -n "$MODEL" ] && [ -n "$NOTES" ]; then
  ENTRY="{\"skill\":\"$SKILL\",\"ts\":\"$TS\",\"outcome\":\"$OUTCOME\",\"model\":\"$MODEL\",\"notes\":\"$NOTES\"}"
elif [ -n "$MODEL" ]; then
  ENTRY="{\"skill\":\"$SKILL\",\"ts\":\"$TS\",\"outcome\":\"$OUTCOME\",\"model\":\"$MODEL\"}"
elif [ -n "$NOTES" ]; then
  ENTRY="{\"skill\":\"$SKILL\",\"ts\":\"$TS\",\"outcome\":\"$OUTCOME\",\"notes\":\"$NOTES\"}"
else
  ENTRY="{\"skill\":\"$SKILL\",\"ts\":\"$TS\",\"outcome\":\"$OUTCOME\"}"
fi

# Append (retry up to 3 times on write failure)
for i in 1 2 3; do
  if echo "$ENTRY" >> "$LOG" 2>/dev/null; then
    exit 0
  fi
  sleep 0.1
done

exit 2
