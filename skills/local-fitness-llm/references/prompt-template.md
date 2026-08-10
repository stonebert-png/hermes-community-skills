# Single-Activity Analysis Prompt Template

Used when sending one workout to the local LLM for coaching analysis. Works with any fitness data source.

## Pre-flight Checks

Before assembling the prompt, determine four things about the activity + context:

1. **Solo or group?** — Never assume from the day of the week. Use what the athlete tells you, or leave it out.
2. **Conditions?** — Rain, wind, heat, drafting? This significantly changes effort interpretation.
3. **Did the athlete volunteer how they feel?** — "Felt good/hard" is a valid signal. Include it if given.
4. **Life/schedule context?** — Travel, busy days, schedule shifts? Include it if volunteered — the analysis is much richer when it knows there's a flight the next day or a heavy work week. If it wasn't mentioned, don't fish for it.

If you don't have this context, leave it out — the model draws better conclusions from raw data alone than from incorrect assumptions. If the athlete corrects you after the first analysis, re-prompt with the correction rather than reinterpreting the output yourself.

## Structure

The prompt has 6 sections:

1. **TODAY'S ACTIVITY** — the workout being analyzed (athlete's preferred units)
2. **RECENT CONTEXT** — recovery %, HRV, load ratio
3. **RECENT ACTIVITIES** — previous ~4 workouts for comparison
4. **LIFECYCLE CONTEXT** — schedule changes, travel, life demands affecting this period
5. **ATHLETE PROFILE** — standing facts about the athlete
6. **ANALYSIS REQUEST** — explicit questions

## Template

```
You are {COACH_NAME}, {ATHLETE_NAME}'s personal coach. Analyze this workout and provide coaching feedback.

TODAY: {day_name}, {date}

## TODAY'S ACTIVITY
- Location: {location}
- Conditions: {solo_or_group}, {weather} (include if known — omit if unsure)
- Duration: {duration}
- Distance: {distance} ({distance_km} km)
- Average Speed: {speed}
- Average Heart Rate: {avg_hr} bpm
- Max Heart Rate: {max_hr} bpm
- RPE (Perceived Effort): {perceived_effort} (only if the athlete logged it — omit if absent)
- Elevation Gain: {elevation}
- Calories: {calories} kcal
- Training Load: {training_load}
- Efficiency Factor: {efficiency_factor} (omit if not available)
- Variation Index: {variation_index} (omit if not available)

## RECENT CONTEXT
Recovery: {recovery_pct}% ({recovery_level})
HRV: {hrv_ms} ms (normal range {hrv_range})
Load Ratio: {load_ratio} — {load_comment} (short-term {st_load}, long-term {lt_load})

## RECENT ACTIVITIES
{recent_activities}

## LIFECYCLE CONTEXT
- {schedule_changes} — e.g. "Traveling Saturday night, heavy yard work today, rest day held"
- {volunteered_feel} — if the athlete said how they felt, include it here
- Note: omit this section entirely if there's no context to add

## ATHLETE PROFILE
- {standing facts — training philosophy, preferences, typical schedule}
- Prefers concise, actionable feedback

## ANALYSIS REQUEST
Provide:
1. **CLASSIFICATION** — What type of workout was this? (Endurance, Tempo, Threshold, Recovery, Mixed)
2. **EFFORT ANALYSIS** — How did the effort compare to recent workouts? Heart rate relative to speed, elevation.
3. **RECOVERY SIGNAL** — Given the recovery/HRV/load context, how well is the athlete recovering?
4. **TREND NOTE** — Any patterns across this week's workouts worth flagging?
5. **NEXT WORKOUT SUGGESTION(S)** — Based on recovery, recent load, and LIFECYCLE CONTEXT if present.

Keep it concise and actionable. Use the athlete's preferred units. No fluff.
```

## Payload Construction

Build the JSON payload with Python `json.dump()`, never a bash heredoc — strict OpenAI-compatible parsers reject unescaped newlines in message content.

```python
import json, subprocess

# Discover the served model name dynamically
result = subprocess.run(
    ["curl", "-s", "http://localhost:8080/v1/models"],
    capture_output=True, text=True, timeout=10
)
model_data = json.loads(result.stdout)
model_name = model_data["data"][0]["id"]  # include any /models/ prefix verbatim

payload = {
    "model": model_name,
    "messages": [{"role": "user", "content": prompt}],
    "max_tokens": 1024,
    "temperature": 0.3
}

with open("/tmp/analysis_payload.json", "w") as f:
    json.dump(payload, f)

result = subprocess.run(
    ["curl", "-s", "-X", "POST",
     "-H", "Content-Type: application/json",
     "--max-time", "120",
     "-d", "@/tmp/analysis_payload.json",
     "http://localhost:8080/v1/chat/completions"],
    capture_output=True, text=True, timeout=130
)
```

## Unit Conversions

| From | To | Factor |
|------|----|--------|
| km | miles | × 0.6214 |
| km/h | mph | × 0.6214 |
| m | ft | × 3.281 |
| min/km pace | min/mi pace | 60 / (km/h × 0.6214) |

## Expected Output Format

The model returns structured markdown with 5 labeled sections matching the ANALYSIS REQUEST. Local models hallucinate the current date — the orchestrator always supplies the correct day name in the prompt and overrides any date claims in the output.
