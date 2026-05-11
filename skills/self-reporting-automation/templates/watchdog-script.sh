#!/bin/bash
# Generic watchdog template for self-reporting automation
# Copy this, replace the check logic, adjust threshold
set -euo pipefail

# ── Config ──
THRESHOLD="${THRESHOLD:-80}"
CHECK_NAME="${CHECK_NAME:-system}"
EXIT_ON_ERROR="${EXIT_ON_ERROR:-0}"

# ── Check function — replace with your own logic ──
check() {
    # Example: disk usage
    # Returns: usage percentage (0-100)
    df / 2>/dev/null | tail -1 | awk '{print $5}' | sed 's/%//'

    # Example: service health
    # curl -sf http://localhost:8080/health > /dev/null 2>&1 && echo 0 || echo 100
}

# ── Report ──
VALUE=$(check || echo "error")
RC=$?

if [ "$RC" -ne 0 ] || [ "$VALUE" = "error" ]; then
    echo "❌ [${CHECK_NAME}] Check failed (exit code ${RC})"
    if [ "$EXIT_ON_ERROR" -eq 1 ]; then
        exit 1  # Will trigger cron alert
    fi
    exit 0  # Silent exit — just logs the error
fi

if [ "$VALUE" -ge "$THRESHOLD" ]; then
    echo "⚠️  [${CHECK_NAME}] at ${VALUE}% — threshold ${THRESHOLD}%"
    exit 0
fi

# Silent = healthy
exit 0
