# Self-Reporting Automation

Cron-based watchdog scripts that produce their own status output, stay silent when healthy, and alert on failure. The "no agent required" pattern for reliable, hands-off automation.

## Overview

Most automation setups involve an agent (e.g., an LLM) checking a service and reporting status. This pattern flips it: **the script IS the job**. It runs on a schedule, produces its own output, and delivers it verbatim. When everything is fine, there's no output — no news is good news. When something breaks, the script generates an alert.

This is more reliable than agent-driven monitoring because:
- No LLM needed to run the check — saves tokens and latency
- Survives container restarts and agent unavailability
- Simple to debug (just run the script manually)
- Self-contained — one file, one schedule entry

## Architecture

```
Cron schedule → script runs → stdout captured
                              ↓
    If non-empty: output delivered as notification
    If empty:     nothing sent (silent = healthy)
    If error:     exit code alerts operator
```

## The Two Patterns

### Pattern 1: Watchdog (pure script)

The script is the entire job. It runs, checks something, and either stays quiet or produces an alert. Perfect for:

- **Disk space checks** — alert when usage exceeds threshold
- **Service health pings** — check if a service responds
- **Memory usage monitoring** — alert when approaching limits
- **Certificate expiry** — email/notify when close to expiry
- **Backup verification** — confirm backup completed and files exist

```bash
#!/bin/bash
set -euo pipefail

THRESHOLD=90

# Check disk usage
usage=$(df / | tail -1 | awk '{print $5}' | sed 's/%//')

if [ "$usage" -ge "$THRESHOLD" ]; then
    echo "⚠️  Disk usage at ${usage}% — threshold is ${THRESHOLD}%"
    echo ""
    echo "Top directories by size:"
    du -sh /* 2>/dev/null | sort -rh | head -10
    exit 0
fi

# Silent exit — no news is good news
exit 0
```

### Pattern 2: Agent-Assisted (script + agent)

The script gathers data, but an LLM processes and formats it into something a human wants to read. The script's output is injected as context for the agent.

Perfect for:

- **Email triage** — script checks inbox, agent summarizes and routes
- **Package tracking** — script fetches tracking status, agent presents a readable update
- **RSS/feed digest** — script fetches new items, agent curates and summarizes
- **System health report** — script gathers metrics, agent writes a narrative summary

```
Cron trigger → Script runs (stdout captured)
                                    ↓
Script output injected into prompt
                                    ↓
Agent loads skills, processes data, writes results
                                    ↓
Formatted report delivered to user
```

## Retention Strategies

For backup-like automation where you keep historical snapshots:

### Simple Rolling
```
Keep last N snapshots. Oldest is pruned each run.
Used for: daily backups under ~100MB
```

### Tiered
```
Daily: keep 7
Weekly: keep 4
Monthly: keep 3
Used for: larger data, long-term retention
```

## Template: Watchdog Script

```bash
#!/bin/bash
set -euo pipefail

# ── Config ──
THRESHOLD=80
CHECK_TARGET="${1:-/}"

# ── Check ──
# Replace this with your actual check logic
VALUE=$(df "$CHECK_TARGET" | tail -1 | awk '{print $5}' | sed 's/%//')

# ── Report ──
if [ "$VALUE" -ge "$THRESHOLD" ]; then
    echo "⚠️  ${CHECK_TARGET} at ${VALUE}% — threshold ${THRESHOLD}%"
    exit 0
fi

# Silent = healthy
exit 0
```

## Template: Agent-Assisted Job

For the agent-assisted pattern, the script collects data and the agent receives it as context:

```bash
#!/bin/bash
# data-collector.sh
# This script runs on cron. Its stdout becomes the agent's input.
set -euo pipefail

echo "=== System Snapshot ==="
echo "Timestamp: $(date -u)"
echo "Uptime: $(uptime -p)"
echo "Memory: $(free -h | head -2)"
echo "Disk: $(df -h /)"
echo "=== Services ==="
systemctl --type=service --state=running 2>/dev/null | head -20 || echo "(status unavailable)"
```

## When to Use Which

| Pattern | When |
|---------|------|
| **Watchdog (script only)** | Pure data movement or threshold checks. No interpretation needed. Script output IS the deliverable. |
| **Agent-Assisted** | Data needs analysis, cross-referencing, creative formatting, or persistent record-keeping. The script is the "eyes"; the agent is the "brain". |

## Pitfalls

- **`set -euo pipefail` + tar failures**: If a file in the include list was deleted, `tar` exits with code 2. Use `|| rc=$?` to capture the exit code without killing the script
- **Host key changes**: Container rebuilds can cause SSH host key verification failures. Use `StrictHostKeyChecking=no` for automation, or pre-seed known_hosts
- **Script failures should be loud**: If the script crashes (non-zero exit), the cron system should alert. Test error paths
- **Don't assume silence = running**: Verify your script actually executes. Add an intentional failure test to confirm the alert path works
