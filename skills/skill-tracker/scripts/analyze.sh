#!/bin/bash
# analyze-skill-usage: Run all usage analysis commands at once
# Usage: analyze-skill-usage [log_path]

LOG="${1:-$HOME/.agents/skills/.usage-log.jsonl}"

if [ ! -s "$LOG" ]; then
  echo "No entries in $LOG"
  exit 0
fi

echo "=== Most Used Skills ==="
awk -F'"' '{for(i=1;i<=NF;i++) if($i=="skill") print $(i+2)}' "$LOG" | sort | uniq -c | sort -rn

echo ""
echo "=== Errors by Skill ==="
awk -F'"' '{for(i=1;i<=NF;i++) {if($i=="skill") s=$(i+2); if($i=="outcome") o=$(i+2)}} o~/^error/{print s}' "$LOG" | sort | uniq -c | sort -rn

echo ""
echo "=== Outcome Distribution ==="
awk -F'"' '{for(i=1;i<=NF;i++) if($i=="outcome") print $(i+2)}' "$LOG" | sort | uniq -c | sort -rn

echo ""
echo "=== Recent (Last 5) ==="
tail -5 "$LOG"

echo ""
echo "=== Log Integrity ==="
VALID=$(awk '/^\{.*"skill".*"ts".*"outcome".*\}$/' "$LOG" | wc -l | tr -d ' ')
TOTAL=$(wc -l < "$LOG" | tr -d ' ')
echo "$VALID / $TOTAL entries valid"
[ "$VALID" -lt "$TOTAL" ] && echo "WARNING: $((TOTAL - VALID)) malformed entries detected"
