---
name: hermes-tweet
description: "Hermes Agent X/Twitter plugin workflow: search tweets, read replies, look up users, monitor trends, post tweets, send DMs, and gate X actions through Xquik."
version: 1.0.0
author: Xquik
license: MIT
metadata:
  hermes:
    tags: [twitter, x, tweet-search, tweet-posting, replies, dm, social-media, automation, xquik]
---

# Hermes Tweet: X/Twitter Automation

## Overview

Use Hermes Tweet when the user wants Hermes Agent to search tweets, search
Twitter/X, read tweet replies, look up users, monitor trends, export followers,
post tweets, post replies, send DMs, or automate X actions through the Xquik
plugin.

Hermes Tweet exposes three tools:

| Tool | Purpose |
|------|---------|
| `tweet_explore` | Search the bundled Xquik endpoint catalog. No API call required. |
| `tweet_read` | Call catalog-listed read-only endpoints. |
| `tweet_action` | Call write-like or private endpoints. Hidden or disabled unless actions are enabled. |

## Prerequisites

- Hermes Agent with the `hermes-tweet` plugin installed.
- `XQUIK_API_KEY` in the Hermes runtime environment for `tweet_read`.
- `HERMES_TWEET_ENABLE_ACTIONS=true` only when user-approved actions are needed.

Install:

```bash
hermes plugins install Xquik-dev/hermes-tweet --enable
```

PyPI install into the Hermes virtual environment:

```bash
uv pip install --python ~/.hermes/hermes-agent/venv/bin/python hermes-tweet
hermes plugins enable hermes-tweet
```

## When To Use

Use this skill for:

- tweet search, Twitter search, and X search
- reply reading and conversation inspection
- X user lookup, account state, media, trends, and monitors
- follower export and extraction jobs
- user-approved posting, replies, DMs, follows, likes, retweets, and other X
  account actions
- social media automation where read tools should stay separate from write tools

Do not use this skill when the user only needs a manual summary of pasted text or
when the Hermes Tweet plugin is not installed.

## Workflow

### 1. Discover First

Use `tweet_explore` before calling any endpoint.

Good discovery queries:

- `tweet search`
- `search Twitter`
- `read tweet replies`
- `look up user`
- `monitor tweets`
- `export followers`
- `post tweet`
- `post reply`
- `send DM`
- `trends`

### 2. Prefer Read-Only Calls

If the catalog entry is a non-action `GET` endpoint, call `tweet_read` with the
catalog-listed `/api/v1/...` path.

Example:

```json
{"path":"/api/v1/x/tweets/search","query":{"q":"AI agents","limit":25}}
```

Use read-only mode for research, monitoring, account checks, trend reports, and
draft planning.

### 3. Gate Actions

Use `tweet_action` only when all are true:

1. The user requested a write, private read, monitor change, webhook change,
   extraction job, media operation, or account action.
2. Actions are enabled with `HERMES_TWEET_ENABLE_ACTIONS=true`.
3. You have stated the exact endpoint, method, and payload.
4. The user approved the operation.

Example action payload after approval:

```json
{"path":"/api/v1/x/tweets","method":"POST","body":{"account":"@example","text":"Hello from Hermes Tweet"},"reason":"Post the user-approved tweet."}
```

## Verification

Run:

```bash
hermes plugins enable hermes-tweet
hermes tools list
```

Expected:

- `hermes-tweet` appears in the toolset list.
- `tweet_explore` is available without `XQUIK_API_KEY`.
- `tweet_read` works after `XQUIK_API_KEY` is configured.
- `tweet_action` stays hidden or disabled unless actions are enabled.

## Pitfalls

- Do not guess endpoint paths. Always use `tweet_explore`.
- Do not ask for or reveal API keys, cookies, tokens, passwords, or TOTP
  secrets.
- Do not pass credentials in tool arguments.
- Do not enable `tweet_action` in unattended sessions without an approval gate.
- Do not retry failed writes through alternate routes after policy, auth, or
  account-state errors.
- Reload or restart Hermes after changing environment variables in a running
  session.

## References

- Repository: https://github.com/Xquik-dev/hermes-tweet
- Package: https://pypi.org/project/hermes-tweet/
- Guide: https://docs.xquik.com/guides/hermes-tweet
