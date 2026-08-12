# Hermes Tweet: X/Twitter Automation For Hermes Agent

Hermes Tweet is a workflow for using the `hermes-tweet` plugin inside Hermes
Agent. It helps agents search tweets, read tweet replies, look up users, monitor
X trends, run extraction jobs, and prepare social media actions through Xquik.

The core pattern is simple:

1. Discover the exact Xquik endpoint with `tweet_explore`.
2. Use `tweet_read` for safe read-only work.
3. Use `tweet_action` only after the user approves a write or private account
   operation.

## When To Use

Use this workflow when a Hermes session needs to:

- Search tweets or search X/Twitter for a topic, brand, person, URL, or trend.
- Read tweet replies and inspect conversation context.
- Look up X users, profiles, media, account state, or trends.
- Export followers, monitor tweets, or run extraction jobs.
- Draft, post, reply, like, retweet, follow, or send DMs after approval.
- Keep X automation available to an agent without exposing write tools by
  default.

Do not use it for tasks that only need a pasted tweet, a static URL summary, or
a manual browser inspection with no Xquik API access.

## Setup

Install Hermes Tweet as a Hermes plugin:

```bash
hermes plugins install Xquik-dev/hermes-tweet --enable
```

Or install the PyPI package into the Hermes Python environment:

```bash
uv pip install --python ~/.hermes/hermes-agent/venv/bin/python hermes-tweet
hermes plugins enable hermes-tweet
```

Set the API key in the Hermes runtime environment:

```bash
export XQUIK_API_KEY="xq_..."
export HERMES_TWEET_ENABLE_ACTIONS="false"
```

Keep `HERMES_TWEET_ENABLE_ACTIONS=false` for unattended sessions. Enable actions
only for workflows that include an explicit approval step before posting,
replying, sending DMs, following users, changing monitors, or running other
account operations.

## Workflow

### 1. Discover The Endpoint

Start with a concrete search-intent phrase:

```json
{"query":"tweet search","method":"GET"}
```

Useful discovery queries:

- `search tweets`
- `read tweet replies`
- `look up user`
- `monitor tweets`
- `export followers`
- `post tweet`
- `post reply`
- `send DM`
- `media`
- `trends`

### 2. Use Read-Only Tools First

If the catalog entry is a non-action `GET` endpoint, call `tweet_read` with the
catalog-listed path and query parameters.

Example:

```json
{"path":"/api/v1/x/tweets/search","query":{"q":"Hermes Agent","limit":25}}
```

Use this mode for social listening, trend research, account checks, reply
reading, giveaway audits, and draft planning.

### 3. Gate Every Action

For posting, replying, DMs, follows, monitor changes, media actions, extraction
jobs, or other private account operations:

1. Confirm `HERMES_TWEET_ENABLE_ACTIONS=true`.
2. State the exact endpoint and payload.
3. Ask for user approval.
4. Call `tweet_action` only after approval.

Example approved action payload:

```json
{"path":"/api/v1/x/tweets","method":"POST","body":{"account":"@example","text":"Hello from Hermes Tweet"},"reason":"Post the user-approved tweet."}
```

## Verification

After installing or updating the plugin:

```bash
hermes plugins enable hermes-tweet
hermes tools list
```

Expected behavior:

- The `hermes-tweet` toolset appears in `hermes tools list`.
- `tweet_explore` is available without an API key.
- `tweet_read` works after `XQUIK_API_KEY` is configured.
- `tweet_action` stays hidden or unavailable unless
  `HERMES_TWEET_ENABLE_ACTIONS=true`.

## Pitfalls

- Do not guess endpoint paths. Always start with `tweet_explore`.
- Do not pass API keys, cookies, tokens, or passwords in tool arguments.
- Do not expose action tools in unattended cron or gateway sessions.
- Do not retry failed writes through a different route after auth, policy, or
  account-state errors.
- If Hermes was already running when the environment changed, reload or restart
  the session before testing `tweet_read`.

## References

- Hermes Tweet repository: https://github.com/Xquik-dev/hermes-tweet
- PyPI package: https://pypi.org/project/hermes-tweet/
- Official guide: https://docs.xquik.com/guides/hermes-tweet
