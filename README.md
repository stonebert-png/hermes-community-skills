# Hermes Community Skills

**Curated, production-tested skills for [Hermes Agent](https://hermes-agent.nousresearch.com).**

This repository contains reusable Hermes Agent skills — self-contained markdown workflows that extend what your agent can do. Each skill covers a specific domain (QA testing, memory management, automation patterns, research methodology) and can be imported directly into your Hermes setup.

## Quick Start

```bash
# Clone the repo
git clone https://github.com/stonebert-png/hermes-community-skills.git

# Copy a skill into your Hermes skills directory
cp -r hermes-community-skills/skills/dogfood ~/.hermes/skills/

# Load it in a session
hermes --skills dogfood
```

Or cherry-pick individual skills via the raw GitHub URLs if you want to reference them without cloning.

## Skills

| Skill | Category | Description |
|-------|----------|-------------|
| [dogfood](skills/dogfood/) | QA / Testing | Systematic 5-phase web application QA with issue taxonomy, evidence collection, and structured bug reports. Pairs with the Hermes browser toolset. |
| [hermes-tweet](skills/hermes-tweet/) | Social / Automation | X/Twitter automation workflow for Hermes Agent: search tweets, read replies, look up users, monitor trends, post tweets, send DMs, and gate account actions through Xquik. |
| [agent-memory-hygiene](skills/agent-memory-hygiene/) | Agent Management | Audit, compress, and restructure your agent's memory entries — redirecting procedural detail to skill references while keeping what matters. |
| [self-reporting-automation](skills/self-reporting-automation/) | DevOps / Reliability | Cron-based watchdog scripts that produce their own status output, stay silent when healthy, and alert on failure. The `no_agent=true` pattern for hands-off automation. |
| [selfhosted-research-methodology](skills/selfhosted-research-methodology/) | Research | Systematic approach to finding, evaluating, and recommending self-hosted alternatives to commercial SaaS products. Uses awesome-selfhosted scraping + infrastructure-aware evaluation. |
| [local-fitness-llm](skills/local-fitness-llm/) | Privacy / Health | Local-first fitness intelligence pipeline: fetch workout data via MCP, analyze with a local LLM, archive. Health data never touches cloud models. |

## File Format

Each skill directory contains:

- **`SKILL.md`** — The Hermes-native importable file. Save this to `~/.hermes/skills/<name>/SKILL.md` to make it available in Hermes sessions.
- **`README.md`** — Standalone documentation of the workflow, written for readers who don't use Hermes. The concepts transfer to any agent system.
- **`references/`** — Supporting documentation (taxonomies, templates, examples).
- **`scripts/`** — Helper scripts for cron jobs, automation, or data processing.
- **`templates/`** — Reusable templates (report formats, script skeletons, etc.).

## Why Skills?

Hermes Agent skills are markdown files with YAML frontmatter that teach your agent a specific workflow. They load into the agent's context window, giving it step-by-step instructions, tool commands, and known-edge-cases for a task. They're the Hermes equivalent of a well-documented procedure — importable, shareable, version-controllable.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on adding or improving skills.

## License

MIT — use freely, share widely.
