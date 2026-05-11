---
name: self-reporting-automation
description: "Build cron-based watchdog scripts that self-report status: silent when healthy, alert on failure. Covers no_agent and agent-assisted patterns."
version: 1.0.0
author: stonebert-png
license: MIT
metadata:
  hermes:
    tags: [automation, cron, watchdog, devops, reliability]
---

# Self-Reporting Automation

## Overview

Build automated watchdog systems using the `no_agent=true` cron pattern — scripts that produce their own status output, stay silent when healthy, and alert on failure. Also covers the agent-assisted pattern where a script gathers data and an LLM processes it.

**Core principle:** The script should be self-contained and self-reporting. The agent sets it up; the script runs itself.

## Architecture

```
Cron schedule → no_agent=true script → status check
                                    ↓
                            Condition met? → Output → Delivery
                            Condition OK?  → Silent exit
```

### Key Pattern: no_agent Watchdog

The script runs without the agent — it's a bash script that produces its own output. The cron system captures stdout and delivers it verbatim.

**Benefits:**
- No LLM needed for routine checks
- Survives agent restarts
- Simple to debug (run the script manually)
- Zero token cost for routine operations

## Template Script

```bash
#!/bin/bash
set -euo pipefail

# ── Config ──
THRESHOLD="${THRESHOLD:-80}"

# ── Check ──
VALUE=$(df / | tail -1 | awk '{print $5}' | sed 's/%//')

# ── Report ──
if [ "$VALUE" -ge "$THRESHOLD" ]; then
    echo "⚠️  Disk at ${VALUE}% — threshold ${THRESHOLD}%"
    exit 0
fi

# Silent = healthy
exit 0
```

## Agent-Assisted Pattern

For tasks where the script gathers data but an LLM should process and format it:

```
Cron trigger → Script runs (stdout captured) → Script stdout injected into prompt
    ↓
Agent loads prompt + script output + skills
    ↓
Agent processes data, writes output, delivers report
```

### When to use which

| Pattern | When |
|---------|------|
| `no_agent=true` (watchdog) | Pure data movement — backup, disk check, health ping. No interpretation needed. |
| script + prompt + skills (assisted) | Data needs analysis, cross-referencing, formatting, or persistent record-keeping. |

## Retention Strategies

### Simple Rolling
```
Keep last N snapshots. Oldest pruned each run.
find /backup/path -maxdepth 1 -type d -name '20*' | sort | head -n -14 | xargs rm -rf
```

### Tiered
```
Daily: keep 7
Weekly: keep 4
Monthly: keep 3
```

## Pitfalls

- **`set -euo pipefail` + tar failures**: If a file in the tar include list was removed, tar exits with code 2 before the exit-code check is reached. Capture with `|| rc=$?` instead.
- **SSH host key changes**: Container rebuild can cause `Host key verification failed`. Use `StrictHostKeyChecking=no` for automation.
- **Script failures on exit**: A non-zero exit code sends an error alert. Test error paths to confirm the alert mechanism works.
- **Agent-assisted: tool approval halts**: Design the prompt so the agent can do everything in a single autonomously-approved burst. Avoid tool calls that require user approval mid-task.
