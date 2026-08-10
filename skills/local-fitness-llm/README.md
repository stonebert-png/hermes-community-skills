# Local Fitness LLM

A privacy-first pattern for turning raw workout data into structured coaching analysis using a local LLM. Health data never leaves your hardware — no cloud model provider ever sees heart rate, recovery, or training-load data.

## Why

Fitness platforms collect deeply personal data. Sending that data to third-party AI services to get training advice is the default today, but it doesn't have to be. Modern local inference hardware (a single GPU or a Mac) can run a capable open-weight model that does the analysis just as well. This pipeline puts the analysis where the data lives.

## How it works

```
Workout data (API/MCP) → Orchestrator → Local LLM (OpenAI-compatible endpoint) → Archive → Report
```

The pattern has five stages:

1. **Fetch** — pull activities and context (recovery, load, sleep) from the fitness platform's API or MCP server. Query at least 3 days back: "last 48h" is a rolling window, and a date range of yesterday..today silently misses rides from the day before yesterday.
2. **Build the prompt** — format the fetched data as clean structured markdown (sections, tables). Do not attempt to re-parse API output as JSON; most fitness MCP servers return human-readable text, and JSON re-parsing hits nested-escape corruption.
3. **Analyze locally** — send the prompt to your local inference server (llama.cpp, LM Studio, vLLM, Ollama) via its OpenAI-compatible endpoint. Discover the served model name dynamically rather than hardcoding it. Use generous timeouts (local inference at ~18 tok/s means a 40-60s response is normal).
4. **Archive** — save three artifacts before reporting anything: raw JSON, a markdown record, and the analysis text. Deduplicate by activity ID with a date+distance secondary check to avoid re-analyzing archived activities.
5. **Report** — a concise summary with the key takeaway, in the athlete's preferred units.

## Key lessons (production-tested)

- **The LLM has no calendar.** Local models hallucinate the current date. Compute the day of week programmatically and inject it into the prompt; never ask the model to derive it.
- **The LLM defaults to its most common answer.** Asked for a daily workout recommendation without day-of-week context, a model will repeat its most frequent suggestion. If you use a weekly schedule (e.g. specific workout types on specific days), inject the day's anchor into the prompt.
- **Subjectivity is data.** Athlete-reported "felt good/hard" often outpaces objective recovery metrics, especially after a break. Include it when volunteered.
- **Flat stats hide structured workouts.** Interval repeats look like "moderate tempo" to a summary-stat analysis. Re-prompt with lap-level structure when the athlete provides it.
- **Conditions matter.** The same average speed and heart rate mean different things solo-in-rain vs. group-draft. Inject known conditions into the prompt.
- **Watch for sentinel values.** APIs return placeholder values (e.g. 655.35) for unavailable metrics. Treat them as "not available", not real data.
- **Retry, don't fall back.** If the local server is briefly down, a health-check restart usually fixes it within seconds — retry once before falling back to rule-based logic.

## Automation

The same flow powers three outputs: conversational analysis on demand, a nightly archive job (retrospective), and a morning recommendation pushed to a display like a Tidbyt (prospective).

## Components

- `SKILL.md` — Hermes Agent skill file. Save to `~/.hermes/skills/<name>/SKILL.md` to use it in Hermes sessions.
- `references/prompt-template.md` — a proven single-activity analysis prompt template.
- `scripts/` — helper scripts, all configurable via CLI args or env vars (no hardcoded paths or device IDs):
  - `sport-listing-parser.py` — parse a raw listing into a season master JSON + markdown log
  - `season-trend-analyzer.py` — season trend analysis via your local LLM (auto-discovers the served model)
  - `tidbyt-push.py` — push a pixlet-rendered WebP to a Tidbyt with cert-error retry

## Requirements

- A fitness platform with API or MCP access (COROS, Garmin, Strava, Oura, etc.)
- A local inference server with an OpenAI-compatible endpoint
- An orchestrator agent with terminal + file tools
- An archive directory (`raw/`, `records/`, `analysis/` subdirectories)

## License

MIT
