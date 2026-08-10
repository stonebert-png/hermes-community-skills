#!/usr/bin/env python3
"""
Parse a fitness platform sport-records listing into structured JSON + markdown master log.

Reads a raw listing text file, extracts per-activity records (duration, distance,
speed, HR, calories, location, label ID), and writes two artifacts:
  - <data_dir>/raw/<year>-season-master.json   (machine-readable)
  - <data_dir>/records/<year>-season-master.md (human-readable log table)

Usage:
    python3 coros-listing-parser.py <listing_file> [--data-dir PATH]

Defaults:
    listing_file: required
    --data-dir:   $FITNESS_DATA_DIR, else ~/fitness-data
"""
import json, os, re, sys, argparse
from datetime import datetime

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def default_data_dir():
    return os.environ.get("FITNESS_DATA_DIR", os.path.expanduser("~/fitness-data"))


def parse_records(text):
    records = []
    current = {}
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        m = re.match(r"\s*(\d+)\.\s+(.+?)\s+[—–-]\s+(\d{4}-\d{2}-\d{2})", line)
        if m:
            if current.get("sport_type") and current.get("duration_hms"):
                records.append(current)
            current = {"num": int(m.group(1)), "sport_type": m.group(2).strip(), "date": m.group(3)}
            dt = datetime.strptime(m.group(3), "%Y-%m-%d")
            current["day_of_week"] = DAYS[dt.weekday()]
            current["iso_date"] = m.group(3)
            continue
        m = re.match(r"Location:\s+(.+)", line)
        if m:
            current["location"] = m.group(1).strip()
            continue
        m = re.match(r"Start Coordinates:\s+([\d\.\-]+),\s+([\d\.\-]+)", line)
        if m:
            current["start_coords"] = [float(m.group(1)), float(m.group(2))]
            continue
        if "Duration:" in line or "Distance:" in line or "Avg" in line or "Calories:" in line:
            for part in line.split("|"):
                part = part.strip()
                m2 = re.search(r"Duration:\s*([\d:]+)", part)
                if m2:
                    current["duration_hms"] = m2.group(1)
                    dp = m2.group(1).split(":")
                    current["duration_min"] = int(dp[0])*60 + int(dp[1]) + (int(dp[2])/60 if len(dp) > 2 else 0)
                    continue
                m2 = re.search(r"Distance:\s*([\d\.]+)\s*km", part)
                if m2:
                    current["distance_km"] = float(m2.group(1)); continue
                m2 = re.search(r"Average Speed:\s*([\d\.]+)\s*km/h", part)
                if m2:
                    current["avg_speed_kmh"] = float(m2.group(1)); continue
                m2 = re.search(r"Avg HR:\s*(\d+)\s*bpm", part)
                if m2:
                    current["avg_hr_bpm"] = int(m2.group(1)); continue
                m2 = re.search(r"Calories:\s*(\d+)\s*kcal", part)
                if m2:
                    current["calories_kcal"] = int(m2.group(1)); continue
        m = re.search(r"LabelId:\s*(\d+)", line)
        if m:
            current["label_id"] = m.group(1)
            m2 = re.search(r"SportType:\s*(\d+)", line)
            if m2:
                current["sport_type_code"] = int(m2.group(1))
    if current.get("sport_type") and current.get("duration_hms"):
        records.append(current)
    return records


def save_master_json(records, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(records, f, indent=2)
    print(f"SAVED_JSON:{path}")


def save_master_log(records, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines = [f"# Activity Master Log — {records[0]['date'][:4]} Season", ""]
    total_km = sum(r.get("distance_km", 0) for r in records)
    total_min = sum(r.get("duration_min", 0) for r in records)
    lines.append(f"**Period:** {records[0]['date']} – {records[-1]['date']}")
    lines.append(f"**Total Activities:** {len(records)}")
    lines.append(f"**Total Distance:** {total_km:.0f} km")
    lines.append(f"**Total Time:** {int(total_min//60)}h {int(total_min%60)}m")
    lines.append("")
    lines.append("## Activity Log")
    lines.append("")
    lines.append("| # | Date | Day | Type | Duration | Distance | Pace | HR | Location |")
    lines.append("|---|------|-----|------|----------|----------|------|----|----------|")
    for r in records:
        pace = f"{60/r.get('avg_speed_kmh',1):.1f}" if r.get("avg_speed_kmh") else "?"
        dur = r.get("duration_hms", "")
        dist = f"{r.get('distance_km', 0):.1f} km"
        hr = str(r.get("avg_hr_bpm", "?"))
        loc = (r.get("location") or r.get("sport_type", "?"))[:25]
        st = r.get("sport_type", "?").replace("Gravel Bike", "Gravel").replace("Indoor Cycling", "Indoor")
        lines.append(f"| {r['num']} | {r['date']} | {r['day_of_week']} | {st} | {dur} | {dist} | {pace} | {hr} | {loc} |")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"SAVED_LOG:{path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Parse a sport-records listing into JSON + markdown log")
    parser.add_argument("listing_file", help="Path to the raw listing text file")
    parser.add_argument("--data-dir", default=default_data_dir(),
                        help="Data directory (raw/ and records/ subdirs are created here)")
    args = parser.parse_args()

    with open(args.listing_file) as f:
        text = f.read()
    records = parse_records(text)
    if not records:
        print("No records parsed — check the listing format", file=sys.stderr)
        sys.exit(1)
    year = records[0]["date"][:4]
    save_master_json(records, f"{args.data_dir}/raw/{year}-season-master.json")
    save_master_log(records, f"{args.data_dir}/records/{year}-season-master.md")
    total = sum(r.get("distance_km", 0) for r in records)
    print(f"STATS:{len(records)} activities, {total:.0f} total km")
