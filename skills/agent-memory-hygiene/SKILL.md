---
name: agent-memory-hygiene
description: "Audit, compress, and restructure Hermes memory entries — redirecting procedural detail to skill references or external notes."
version: 1.0.0
author: stonebert-png
license: MIT
metadata:
  hermes:
    tags: [memory, maintenance, housekeeping, compression]
---

# Agent Memory Hygiene

## Overview

Hermes memory is a limited resource. Every entry competes for space. This workflow covers periodically auditing memory, identifying compression opportunities, and redirecting durable facts to the right home.

## When to Run

- Memory exceeds ~70% utilization
- User asks about memory compaction
- After a session that generated 2+ new memory entries

## The Audit Workflow

### 1. Read current state

Check memory utilization via the memory tool's return value — it shows usage like `"67% — 1,487/2,200 chars"`.

### 2. Classify each entry with the 3-way test

| Question | If YES → | If NO → |
|----------|----------|---------|
| Is this procedure? (how to do something) | Move to a skill | Keep in memory |
| Is this session-specific detail? (error transcript, config dump) | Move to skill reference | Keep in memory |
| Is this transient state? (task ID, TODO) | Remove — use session_search | Keep in memory |

### 3. Check existing skills for overlap before removing

Use `skill_view(name='existing-skill')` to check if a skill or reference file already covers the content. If so, remove the memory entry — don't duplicate.

### 4. Redirect before removing

- **Procedural content** → `skill_manage(action='write_file', ...)` to save as skill or reference
- **Structured facts** → `fact_store(action='add', ...)` for queryable storage
- **External notes** → write to a local file or note-taking system

### 5. Compress what stays

Target: **each entry under 150 characters**.

Techniques:
- Remove filler: "which means", "the thing is"
- Use abbreviations: cfg for config, ~ for approximately
- Omit how/why — those belong in skills
- Drop parenthetical detail

### 6. Execute with replace/remove

Work through entries one at a time. After each `memory(action='replace')`, read the return value — neighboring entries may have shifted.

## Pitfalls

- **Memory limit is hard** — at the cap, `memory(action='add')` fails. Free space first
- **Don't mix state and procedure** — memory answers "what's the current state?" Skills answer "how do I do X?"
- **Check after every replace** — the entry list can change shape after each operation
- **Pick unique old_text** — at least 20-30 chars spanning a distinctive phrase, not a common noun

## Automated Monitoring

Set up a recurring task (cron or scheduled job) that checks memory usage and alerts when exceeding ~70%. Silent when healthy.
