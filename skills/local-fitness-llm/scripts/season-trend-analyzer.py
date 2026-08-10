#!/usr/bin/env python3
"""
Season trend analysis — reads a season master JSON, builds an aggregated prompt,
sends it to a local LLM (OpenAI-compatible endpoint), saves the analysis.

Usage:
    python3 season-trend-analyzer.py [--data-dir PATH] [--llm-url URL] [--model NAME]

Defaults:
    --data-dir: $FITNESS_DATA_DIR, else ~/fitness-data
    --llm-url:  $LLM_URL, else http://localhost:8080/v1/chat/completions
    --model:    auto-discovered from <llm-url>/models, else $LLM_MODEL

Reads:   <data_dir>/raw/{year}-season-master.json
Writes:  <data_dir>/analysis/{year}-season-trends.md
"""
import argparse, json, os, subprocess, sys
from collections import defaultdict
from datetime import datetime


def default_data_dir():
    return os.environ.get("FITNESS_DATA_DIR", os.path.expanduser("~/fitness-data"))


def discover_model(llm_base):
    """Discover the served model name from the /models endpoint.

    Handles both OpenAI-style ({"data": [{"id": ...}]}) and Ollama-style
    ({"models": [{"name": ...}]}) response shapes.
    """
    try:
        r = subprocess.run(
            ["curl", "-s", "--max-time", "10", f"{llm_base}/models"],
            capture_output=True, text=True, timeout=15
        )
        body = json.loads(r.stdout)
        if "data" in body and body["data"]:
            return body["data"][0].get("id")
        if "models" in body and body["models"]:
            return body["models"][0].get("name") or body["models"][0].get("model")
        return None
    except Exception:
        return None


def build_prompt(records):
    total_km = sum(r.get("distance_km", 0) for r in records)
    total_min = sum(r.get("duration_min", 0) for r in records)
    total_cal = sum(r.get("calories_kcal", 0) for r in records)
    total_rides = len(records)
    hrs, mins = divmod(int(total_min), 60)

    # By month
    months = defaultdict(lambda: {"count": 0, "km": 0, "hrs": []})
    for r in records:
        m = r["date"][:7]
        months[m]["count"] += 1
        months[m]["km"] += r.get("distance_km", 0)
        if "avg_hr_bpm" in r:
            months[m]["hrs"].append(r["avg_hr_bpm"])

    # By type
    types = defaultdict(lambda: {"count": 0, "km": 0, "hrs": []})
    for r in records:
        st = r.get("sport_type", "Unknown")
        types[st]["count"] += 1
        types[st]["km"] += r.get("distance_km", 0)
        if "avg_hr_bpm" in r:
            types[st]["hrs"].append(r["avg_hr_bpm"])

    # Weekday distribution
    wdays = defaultdict(int)
    for r in records:
        wdays[r.get("day_of_week", "?")] += 1

    # Notable
    longest = max(records, key=lambda r: r.get("distance_km", 0))
    hardest = max(records, key=lambda r: r.get("avg_hr_bpm", 0))
    fastest = max(records, key=lambda r: r.get("avg_speed_kmh", 0))

    # High-volume weeks
    weeks = defaultdict(list)
    for r in records:
        dt = datetime.strptime(r["date"], "%Y-%m-%d")
        weeks[dt.strftime("%Y-W%W")].append(r)
    high_vol = sorted(
        [(wk, rs) for wk, rs in weeks.items() if len(rs) >= 4],
        key=lambda x: -sum(r.get("distance_km", 0) for r in x[1])
    )

    month_rows = "".join(
        f"| {m:7s} | {mo['count']} | {mo['km']:4.0f} km | {sum(mo['hrs'])/len(mo['hrs']):.0f} |\n"
        for m, mo in sorted(months.items())
    )
    type_rows = "".join(
        f"| {st:15s} | {t['count']} | {t['km']:4.0f} km | {sum(t['hrs'])/len(t['hrs']):.0f} |\n"
        for st, t in sorted(types.items())
    )
    wk_rows = "".join(
        f"- {wk}: {len(rs)} activities, {sum(r.get('distance_km',0) for r in rs):.0f} km\n"
        for wk, rs in high_vol[:5]
    )
    day_rows = "".join(f"- {d}: {n}\n" for d, n in sorted(wdays.items(), key=lambda x: -x[1]))

    return f"""Analyze this {total_rides}-activity season and provide a concise, actionable review.

## Overview
- Period: {records[0]['date']} to {records[-1]['date']}
- Total: {total_km:.0f} km, {hrs}h {mins}m, {total_cal:,} kcal
- Avg activity: {total_km/total_rides:.1f} km, {total_min/total_rides:.0f} min
- Min avg HR: {min(r.get('avg_hr_bpm',200) for r in records)} | Max avg HR: {max(r.get('avg_hr_bpm',0) for r in records)}

## Monthly Volume
| Month   | Count | Volume | Avg HR |
{month_rows}
## By Type
| Type           | Count | Volume | Avg HR |
{type_rows}
## Day of Week Distribution
{day_rows}
## Notable
- Longest: {longest['date']} ({longest['day_of_week']}) - {longest.get('sport_type')} - {longest.get('distance_km',0):.1f} km, {longest.get('duration_hms')}, HR {longest.get('avg_hr_bpm')}
- Hardest: {hardest['date']} ({hardest['day_of_week']}) - {hardest.get('sport_type')} - HR {hardest.get('avg_hr_bpm')}, {hardest.get('distance_km',0):.1f} km
- Fastest: {fastest['date']} ({fastest['day_of_week']}) - {fastest.get('sport_type')} - {fastest.get('avg_speed_kmh')} km/h

## High Volume Weeks (4+ activities)
{wk_rows}
## Request
1. Fitness trend — HR drift, consistency
2. Volume progression — building or erratic? Recovery weeks present?
3. Training balance — mix across activity types
4. Intensity structure — easy/hard separation? Gray zone?
5. Gaps — what's missing from this dataset?
6. Next 3 months — specific recommendations with monthly targets"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Season trend analysis via local LLM")
    parser.add_argument("--data-dir", default=default_data_dir())
    parser.add_argument("--llm-url", default=os.environ.get("LLM_URL", "http://localhost:8080/v1/chat/completions"))
    parser.add_argument("--model", default=os.environ.get("LLM_MODEL", ""))
    args = parser.parse_args()

    # Find latest season master
    import glob
    masters = sorted(glob.glob(f"{args.data_dir}/raw/*-season-master.json"))
    if not masters:
        print("No season master found", file=sys.stderr)
        sys.exit(1)
    master_path = masters[-1]
    year = os.path.basename(master_path)[:4]

    with open(master_path) as f:
        records = json.load(f)

    prompt = build_prompt(records)
    print(f"Prompt: {len(prompt)} chars", file=sys.stderr)

    model = args.model or discover_model(args.llm_url.rsplit("/v1", 1)[0])
    if not model:
        print("No model specified and /models discovery failed", file=sys.stderr)
        sys.exit(1)

    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 8192, "temperature": 0.3
    }

    result = subprocess.run(
        ["curl", "-s", "-X", "POST", args.llm_url,
         "-H", "Content-Type: application/json",
         "-d", json.dumps(payload)],
        capture_output=True, text=True, timeout=600
    )

    if result.returncode != 0:
        print(f"CURL_ERROR:{result.stderr[:500]}", file=sys.stderr)
        sys.exit(1)

    try:
        body = json.loads(result.stdout)
        analysis = body.get("choices", [{}])[0].get("message", {}).get("content", "No content")
    except json.JSONDecodeError as e:
        analysis = f"Parse error: {e}\n{result.stdout[:2000]}"

    os.makedirs(f"{args.data_dir}/analysis", exist_ok=True)
    path = f"{args.data_dir}/analysis/{year}-season-trends.md"
    with open(path, "w") as f:
        f.write(f"# {year} Season Trend Analysis\n\n")
        f.write(f"*Generated {datetime.now().strftime('%Y-%m-%d %H:%M')} | local LLM ({model})*\n")
        f.write(f"*{len(records)} activities, {sum(r.get('distance_km',0) for r in records):.0f} km*\n\n---\n\n")
        f.write(analysis)
        if not analysis.endswith("\n"):
            f.write("\n")

    print(f"SAVED_ANALYSIS:{path}")
    print(f"DONE: {len(analysis)} chars")
