#!/usr/bin/env python3
"""
Push a pixlet-rendered WebP to a Tidbyt display, with retry on transient cert errors.

Reads device_id + api_key from a config file (JSON). All paths are configurable
via env vars or CLI args so the script is portable across machines.

Usage:
    python3 tidbyt-push.py [--webp PATH] [--installation-id ID] [--key-file PATH]

Env vars (used when CLI args are omitted):
    TIDBYT_KEY_FILE   Config JSON path           (default: ~/.tidbyt_api_key.json)
    TIDBYT_PIXLET     pixlet binary path         (default: pixlet, resolved from PATH)
    TIDBYT_DEVICE_ID  Default device ID          (default: read from config file)

Config file format (JSON):
    {"api_key": "...", "device_id": "..."}

Exits 0 on success, 1 after max_attempts failures. Intended for cron and
interactive use.
"""
import json, os, shutil, subprocess, sys, time

MAX_ATTEMPTS = 2
RETRY_DELAY = 30  # seconds between retries


def default_key_file():
    return os.environ.get("TIDBYT_KEY_FILE", os.path.expanduser("~/.tidbyt_api_key.json"))


def find_pixlet():
    env = os.environ.get("TIDBYT_PIXLET")
    if env:
        return env
    return shutil.which("pixlet") or "pixlet"


def main():
    key_file = default_key_file()
    webp = None
    install_id = "default"

    # Parse CLI args: --webp, --installation-id, --key-file
    args = sys.argv[1:]
    for i, arg in enumerate(args):
        if arg == "--webp" and i + 1 < len(args):
            webp = args[i + 1]
        elif arg == "--installation-id" and i + 1 < len(args):
            install_id = args[i + 1]
        elif arg == "--key-file" and i + 1 < len(args):
            key_file = args[i + 1]

    if not webp:
        print("PUSH FAILED: --webp path required (or set TIDBYT_WEBP)", file=sys.stderr)
        sys.exit(1)

    if not os.path.exists(key_file):
        print(f"PUSH FAILED: Key file not found at {key_file}", file=sys.stderr)
        sys.exit(1)

    with open(key_file) as f:
        cfg = json.load(f)

    api_key = cfg.get("api_key")
    device_id = cfg.get("device_id") or os.environ.get("TIDBYT_DEVICE_ID")

    if not api_key or not device_id:
        print("PUSH FAILED: api_key and device_id required in key file or env", file=sys.stderr)
        sys.exit(1)

    if not os.path.exists(webp):
        print(f"PUSH FAILED: WebP not found at {webp}", file=sys.stderr)
        sys.exit(1)

    pixlet = find_pixlet()

    for attempt in range(1, MAX_ATTEMPTS + 1):
        r = subprocess.run(
            [pixlet, "push",
             "--api-token", api_key,
             "--installation-id", install_id,
             device_id, webp],
            capture_output=True, text=True, timeout=30
        )
        out = (r.stdout or r.stderr).strip()

        if r.returncode == 0:
            print(f"PUSH SUCCESS on attempt {attempt}")
            sys.exit(0)

        is_cert = any(w in out.lower() for w in ["certificate", "x509", "401", "unauthorized"])
        if is_cert and attempt < MAX_ATTEMPTS:
            print(f"Cert error on attempt {attempt}, retrying in {RETRY_DELAY}s...", file=sys.stderr)
            time.sleep(RETRY_DELAY)
        else:
            reason = "cert error" if is_cert else f"rc={r.returncode}"
            print(f"PUSH FAILED after {attempt} attempt(s) ({reason}): {out}")
            sys.exit(1)


if __name__ == "__main__":
    main()
