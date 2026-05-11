# Agent Memory Hygiene

Audit, compress, and restructure your agent's persistent memory. Every agent has a finite memory budget — this workflow keeps it lean, focused, and actionable.

## Overview

Agent memory is a limited resource (e.g., Hermes caps at ~2,200 characters). Every byte competes for space. This workflow helps you periodically audit what's in there, decide what to keep, and move the rest to more appropriate homes (skills, reference files, structured databases).

## When to Run

- Memory usage exceeds ~70% capacity
- After a session that generated 2+ new memory entries
- Periodically during maintenance — every 4-5 sessions

## The Audit Workflow

### 1. Read Current State

Check memory utilization — how many entries, how full, what's there.

### 2. Classify Each Entry — The 3-Way Test

For each entry, ask:

| Question | If YES → | If NO → |
|----------|----------|---------|
| **Is this a procedure?** (how to do something) | Move to a skill | Keep in memory |
| **Is this session-specific?** (error log, config dump, temp state) | Move to reference file | Keep in memory |
| **Is this transient?** (TODO, in-progress status) | Remove — rely on session history | Keep in memory |

### Decision Matrix

| Entry type | Keep in memory? | Ideal home |
|---|---|---|
| User preferences & corrections | ✅ Yes — keep tight | Memory |
| Environment facts (paths, IPs, versions) | ✅ Yes — keep tight | Memory |
| Recurring procedural workflow | ❌ No | Skill file |
| Session-specific detail (error logs, full config dumps) | ❌ No | Skill reference file |
| Task IDs, TODO progress | ❌ No | Session history or task system |
| Hardware specs | ❌ No | External notes |
| Infrastructure config (schedules, endpoints) | ❌ No | Skill reference file or notes |

### 3. Check Existing Storage Before Removing

Before deleting procedural content, check if a skill or reference file already covers it. If so, remove the memory entry entirely — don't duplicate.

### 4. Redirect Before Removing

Move durable content to the right home first, then prune the memory entry:

- **Procedural workflows** → Create or update a skill file
- **Reference data** → Write to a reference doc or structured database
- **System configs** → External notes or infrastructure docs

### 5. Compress What Stays

Target: **each entry under 150 characters**.

Techniques:
- Remove filler: "the thing is", "which means", "in order to"
- Use abbreviations: K for thousand, ~ for approximately, cfg for config
- Omit how/why — those belong in skills
- Drop parenthetical detail that won't be needed again
- Use short references: "PC specs → Notes: LM Studio PC Setup.md"

### 6. Execute One at a Time

When replacing or removing entries, work through them individually. After each operation, re-read the current state — neighboring entries may have shifted or auto-compressed.

### 7. Verify

After pruning, confirm:
- No critical information was lost
- Redirected content exists in its new home
- Memory is comfortably under the cap

## Automated Monitoring

Set up a recurring task to check memory usage and alert when it exceeds a threshold (e.g., 70%). The task should be silent when healthy and only notify when action is needed.

```bash
# Pseudocode for a memory watchdog
# Read memory usage
# If usage > 70%: send alert with current entries
# Else: exit silently (no news is good news)
```

## Pitfalls

- **Don't mix state and procedure** — memory answers "what's the current state?" Skills answer "how do I do X?" A long memory entry is always a sign it should be a skill or reference file
- **Memory limits are hard** — adding new entries fails when the cap is reached. Free space first
- **Check after every operation** — the entry list can change shape after a replace or remove
- **Don't batch changes blindly** — each operation can affect the positions or content of other entries
