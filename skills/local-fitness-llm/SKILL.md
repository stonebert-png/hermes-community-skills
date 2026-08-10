---
name: local-fitness-llm
description: "Local-first fitness intelligence: fetch workout data via MCP, analyze with a local LLM, archive. Health data never touches cloud models."
version: 1.0.0
author: stonebert-png
license: MIT
metadata:
  hermes:
    tags: [fitness, privacy, local-llm, mcp, pipeline, automation, health]
---

# Local Fitness LLM

## Overview

A privacy-first pipeline that turns raw workout data from a wearable/fitness platform into structured coaching analysis, using a **local LLM** for all interpretation. The core principle: health data never leaves your hardware. No cloud model provider ever sees heart rate, recovery, or training-load data.

The pipeline is platform-agnostic in shape: **Fetch → Build prompt → Analyze locally → Archive → Report**. It works with any fitness platform that exposes an API or MCP server (COROS, Garmin, Strava, Oura, etc.) and any local inference server with an OpenAI-compatible endpoint (llama.cpp, LM Studio, vLLM, Ollama).

```
Workout data (MCP) → Orchestrator → Local LLM (OpenAI-compatible) → Archive → Report
```

## Prerequisites

1. **Data source with MCP or API access** — e.g. a COROS MCP server exposing `querySportRecords`, `getActivityDetail`, recovery and load queries. Any server returning human-readable text is fine.
2. **Local LLM inference server** — llama.cpp, LM Studio, or similar, reachable at a localhost endpoint (e.g. `http://localhost:8080/v1/chat/completions`). The model must be fast enough for interactive use (roughly 15-25 tok/s is workable).
3. **Orchestrator** — an agent (Hermes, or any LLM agent with terminal + file tools) that fetches data, builds prompts, and archives results.
4. **Archive directory** — a local or NAS location with three subdirectories: `raw/`, `rides/` (or `records/`), `analysis/`.

## Core Flow

```
Fetch → Build prompt → curl local LLM → Save 3 files → Report
```

### Step 1: Fetch

- Query the fitness platform for the relevant time window via MCP tools.
- Pull detail records for each activity (duration, distance, speed, heart rate, elevation, training load).
- Optional context: recovery %, HRV, sleep score, training-load ratio, perceived effort (if the athlete logged it).

**Rolling-window gotcha:** "last 48h" is a rolling window, not "yesterday + today". A ride from the day before yesterday at 10 AM is only ~39h old at 1 AM the next morning — a `yesterday..today` date range misses it. Always query at least 3 days back: `startDate = day_before_yesterday`, `endDate = today`. The API dedupes overlapping results; filter duplicates on your side.

### Step 2: Build the Prompt

**Never re-parse MCP output as JSON.** Most fitness MCP servers return clean human-readable text (nested-escape corruption makes `json.loads()` on tool output a crash loop). Read the text, format it into a structured markdown document (sections, tables, bullet lists), and use that as the LLM prompt content.

**Never build the JSON payload with bash heredocs.** Multi-line prompt text with quotes breaks JSON escaping. Use Python's `json.dump()` to write the payload file, then `curl -d @payload.json`.

Two payload strategies:
- **Simple payloads** (single activity): inline Python `json.dump` + curl.
- **Multi-metric reports** (weekly, seasonal): assemble clean structured plaintext first (sections + tables), write to a data file, then curl with that file's contents as the user message. Works on the first try, no escaping issues.

**Discover the model name dynamically** from the inference server, don't hardcode it:

```bash
curl -s http://localhost:8080/v1/models | python3 -c "import sys,json; print(json.load(sys.stdin)['data'][0]['id'])"
```

Use the exact returned value (including any server path prefix like `/models/...`) in the payload — the server may reject names that don't match its registered ID exactly.

**Compute the day of week programmatically, never trust the LLM.** Local models routinely hallucinate the current date (a model told "today is ${DATE}" may say Wednesday when it's Thursday, which silently breaks any day-of-week logic like weekly ride anchors). Run:

```bash
TODAY=$(python3 -c "import datetime; print(datetime.datetime.now().strftime('%A'))")
```

Inject `$TODAY` into the prompt. Also: if you use a weekly schedule anchor (e.g. specific workout types on specific days), inject the day's anchor into the prompt — models default to their most common answer (e.g. TEMPO) when asked for a recommendation without day context.

### Step 3: Analyze Locally

```bash
curl -s --max-time 120 -X POST http://localhost:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d @payload.json
```

- **Use `--max-time 120`**, not the default 60s. Local inference at ~18 tok/s means a multi-activity analysis (500 input tokens → 800 output tokens) takes 40-60s.
- **The LLM knows nothing about the world** — it has no calendar, no weather, no context. Supply everything it needs in the prompt: the correct date, conditions if known, and any athlete-volunteered context (how they felt, schedule changes). Do not let it invent context it wasn't given.
- **Sequential calls can return empty.** A second request immediately after a long generation may return nothing. Detect empty responses and retry after ~30s rather than skipping the activity.

### Step 4: Save Before Presenting

Always archive three artifacts before reporting anything:

| Artifact | Path | Format |
|----------|------|--------|
| Raw data | `{archive}/raw/{date}_{slug}.json` | Full API detail |
| Record | `{archive}/records/{date}_{slug}.md` | Markdown table |
| Analysis | `{archive}/analysis/{date}_{slug}.md` | Full LLM output |

Save-then-report is non-negotiable: if the report is delivered but the archive write failed, the data is lost and the pipeline can't dedupe.

**Dedup before analyzing:** check which activities are already archived by grepping the raw files for the activity ID/label. Missing IDs mean re-processing and wasted local LLM tokens on every run. After finding a "new" activity, do a secondary check by date + distance proximity against existing raw files (within ~5%) — legacy archives may lack the ID field.

### Step 5: Report

Concise summary with the LLM's key takeaway. Use the athlete's preferred units (imperial/metric — convert programmatically, don't trust the LLM's unit handling).

## Automation

The same flow drives three output paths:

| Path | Trigger | Output |
|------|---------|--------|
| Conversational | Athlete asks | Discord/chat report |
| Nightly archive | Cron (e.g. 1 AM) | Retrospective: fetch, dedup, analyze, archive |
| Daily recommendation | Cron (e.g. 7 AM) | Prospective: recovery check → today's recommendation → push to a display (Tidbyt, etc.) |

**Proxy health-check retry pattern** (for cron jobs against a local inference server):

1. First curl fails (refused, empty, timeout) → run a proxy health check script that auto-restarts the server if it's down
2. Wait ~3 seconds for restart
3. Retry the same curl once
4. If still failing → fall back to a rule-based default (e.g. a weekly anchor schedule) rather than failing the whole job

Do **not** fall back to rule-based immediately on the first failure — a health-check restart usually succeeds within seconds, and the data-driven recommendation is often meaningfully different from the rule-based default.

## References

- `references/prompt-template.md` — a proven single-activity analysis prompt template (6-section structure, unit conversions, expected output format)

## Scripts

| Script | Purpose |
|--------|---------|
| `scripts/sport-listing-parser.py` | Parse a raw sport-records listing into `raw/{year}-season-master.json` + `records/{year}-season-master.md` |
| `scripts/season-trend-analyzer.py` | Aggregate a season master into a trend prompt, send to the local LLM, save `analysis/{year}-season-trends.md` |
| `scripts/tidbyt-push.py` | Push a pixlet-rendered WebP to a Tidbyt display with retry on transient cert errors |

All scripts read config from CLI args or env vars (`FITNESS_DATA_DIR`, `LLM_URL`, `LLM_MODEL`, `TIDBYT_KEY_FILE`, `TIDBYT_PIXLET`) — no hardcoded paths, device IDs, or endpoints.

## Pitfalls

- **Never route health data through cloud models.** The entire point of the pipeline is local analysis. If a subagent or tool routes data to a cloud provider (even accidentally, via default model inheritance), you've violated the privacy boundary. Use direct local calls, not delegation to subagents that may inherit cloud defaults.
- **Don't assume activity type from the day of the week.** A schedule says "group ride Monday", but weather, illness, or plan changes happen. Analyze the raw data only; if the athlete corrects you with real context (solo, rain, no drafting), re-prompt the LLM with the correction — don't reinterpret its output yourself.
- **Flat stats hide structured workouts.** A ride with a warmup, interval repeats, and cooldown looks like "moderate tempo" to a flat-stat summary. If the athlete provides lap-level detail, always re-prompt the LLM with the real structure.
- **Include conditions in the prompt.** A solo 18 mph ride in rain at 155 bpm is a very different effort than the same stats in a group draft. If the athlete volunteers context (weather, drafting, solo), inject it.
- **Subjective feel is a valid signal.** Athlete-reported "felt good/hard" often outpaces objective recovery metrics, especially coming back from a break. Include it in the prompt when volunteered.
- **The LLM hallucinates dates.** Supply the correct date programmatically and override any date claims in its output (e.g. on a recommendation display).
- **Raw API fields can be placeholder sentinel values.** Some APIs return sentinel values (e.g. 655.35) for metrics that are unavailable. Treat them as "Not available" — don't report them as real data.
- **Don't parse MCP output as JSON.** It's human-readable text; format it into sections and send it as the prompt. JSON re-parsing hits nested-escape corruption.
- **Slow inference is not a timeout bug.** At ~18 tok/s, a long analysis genuinely takes 40-60s. Set generous curl timeouts and wait.
