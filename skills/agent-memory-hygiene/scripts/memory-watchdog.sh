#!/bin/bash
# Memory Usage Watchdog
# Silent when healthy, alerts when memory exceeds threshold
# Designed for cron use — no output = all clear

set -euo pipefail

HERMES_HOME="${HOME:-/home/hermes}"
MEMORY_DIR="$HERMES_HOME/.hermes/memories"
THRESHOLD_PCT=70

# Read memory files
MEMORY_FILE="$MEMORY_DIR/MEMORY.md"
USER_FILE="$MEMORY_DIR/USER.md"

# Rough character counting (doesn't parse frontmatter — just counts total)
total_chars=0
cap=0

if [ -f "$MEMORY_FILE" ]; then
    size=$(wc -c < "$MEMORY_FILE" | tr -d ' ')
    total_chars=$((total_chars + size))
fi

if [ -f "$USER_FILE" ]; then
    size=$(wc -c < "$USER_FILE" | tr -d ' ')
    total_chars=$((total_chars + size))
fi

# Estimate cap from config or use default 2200
cap=2200

usage_pct=$(( total_chars * 100 / cap ))

if [ "$usage_pct" -ge "$THRESHOLD_PCT" ]; then
    echo "⚠️  Memory usage at ${usage_pct}% (${total_chars}/${cap} chars) — threshold is ${THRESHOLD_PCT}%"
    echo ""
    echo "Current memory entries:"
    echo "--- MEMORY.md ---"
    head -50 "$MEMORY_FILE" 2>/dev/null || echo "(empty)"
    echo ""
    echo "--- USER.md ---"
    head -50 "$USER_FILE" 2>/dev/null || echo "(empty)"
    echo ""
    echo "Consider running the agent-memory-hygiene workflow to audit and compress."
    exit 0
fi

# Silent exit — no news is good news
exit 0
