# watch-change: example checks

Copy the closest one into `$WATCH_DIR/check.sh` and change what it reads. Each runs once per poll and is read-only.

## A LaunchAgent job and the disk it cleans (macOS)

Watched with `1d 2d --every 10m`: the job's nightly sweep happens once a day, so a 12 h window would never see it.
The first run of this check caught the job's `git fetch` starting background maintenance that raced
its own `rm -rf`, which the job's exit code (0) did not show.

```bash
#!/bin/bash
set -u
JOB=com.example.disk-cleanup
HM=~/Library/Logs/disk-cleanup.log
ERR=~/Library/Logs/disk-cleanup.err.log
now=$(date +%s)
prev=$(cat "$WATCH_DIR/prev" 2>/dev/null || echo "$now"); echo "$now" > "$WATCH_DIR/prev"
[ -f "$WATCH_DIR/err-start" ] || wc -l < "$ERR" > "$WATCH_DIR/err-start"

free=$(df -g /System/Volumes/Data | awk 'NR==2{print $4}')
[ "$free" -lt 10 ] && { echo "ISSUE: free space ${free} GB"; exit 1; }
code=$(launchctl print "gui/$(id -u)/$JOB" 2>/dev/null | awk -F'= ' '/last exit code/{print $2; exit}')
[ -z "$code" ] && { echo "ISSUE: $JOB is not loaded"; exit 1; }
[ "$code" != 0 ] && { echo "ISSUE: $JOB last exited $code"; exit 1; }
last=$(grep ' disk-cleanup done:' "$HM" | tail -1)
last_ts=$(date -j -f '%Y-%m-%dT%H:%M:%S' "${last:0:19}" +%s 2>/dev/null || echo 0)
# A gap since the previous poll means the Mac slept, and launchd runs the job again after wake.
[ $((now - prev)) -lt 900 ] && [ $((now - last_ts)) -gt 9000 ] && { echo "ISSUE: no run for $(( (now - last_ts) / 60 )) min"; exit 1; }
new_err=$(tail -n +"$(( $(cat "$WATCH_DIR/err-start") + 1 ))" "$ERR" | grep -v -e 'not a git repository' -e 'cannot change to' | head -3)
[ -n "$new_err" ] && { echo "ISSUE: new error output: $new_err"; exit 1; }
echo "free=${free}G last_run=${last:11:5}"
```

## A deployed service (logs and alarms)

```bash
#!/bin/bash
set -u
# Use the repo's redacting log skill where one exists; this shape only counts.
errors=$(aws logs filter-log-events --profile <profile> --log-group-name <group> \
  --start-time $(( ($(date +%s) - 600) * 1000 )) --filter-pattern '?ERROR ?Exception' \
  --query 'length(events)' --output text)
[ "$errors" -gt 0 ] && { echo "ISSUE: $errors errors in the last 10 min"; exit 1; }
alarms=$(aws cloudwatch describe-alarms --profile <profile> --alarm-name-prefix <prefix> \
  --state-value ALARM --query 'length(MetricAlarms)' --output text)
[ "$alarms" -gt 0 ] && { echo "ISSUE: $alarms alarms firing"; exit 1; }
echo "errors=0 alarms=0"
```
